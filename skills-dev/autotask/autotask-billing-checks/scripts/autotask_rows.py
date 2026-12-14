#!/usr/bin/env python3
"""Turn raw Autotask connector rows into the rows `tally.py` counts (very early alpha, 13 Dec 2026).

    python3 scripts/autotask_rows.py KIND --data raw.json [--now 2026-12-13T08:00:00Z] > rows.json

KIND is reply, resolution, billing, contract, project or sla. `raw.json` holds the `items` lists exactly as
`query_entity` returned them, by name: tickets, notes, history, time_entries, contracts, projects, tasks.
Every join, sum, age and comparison happens here, so the model only copies rows.

A value that cannot be worked out is null, and tally.py counts null as not known. A list that was never read
(absent from raw.json) gives null; a list that was read and is empty gives 0.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone

# Notes the platform writes. They say nothing about who spoke last.
SYSTEM_NOTES = {"RMM Note", "BDR Note", "Workflow Rule Action Note", "Workflow Rule Note - Task", "Outsource Workflow Note",
                "Duplicate Ticket Note", "Absorbed Another Ticket", "Merged Into Ticket", "Copied to Project", "Forward/Modify Note"}
STATUS_LINE = re.compile(r"Status changed from (?P<old>.+?)\s*[\r\n]+\s*Time in status:\s*(?P<time>.*?)\s+to (?P<new>.+)", re.S)


def rid(v):
    return v.get("id", v.get("value")) if isinstance(v, dict) else v


def name(v):
    if isinstance(v, dict):
        return v.get("label") or v.get("name") or str(rid(v))
    return None if v is None else str(v)


def when(v):
    if not v:
        return None
    d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def hours(a, b):
    return None if a is None or b is None else round((b - a).total_seconds() / 3600, 1)


def pct(part, whole):
    return round(100 * part / whole, 1) if part is not None and whole else None


def by(rows, field):
    out = defaultdict(list)
    for r in rows or []:
        out[rid(r.get(field))].append(r)
    return out


def index(rows):
    return {r["id"]: r for r in rows or []}


def ticket_base(t):
    return {"id": t["id"], "ticketNumber": t.get("ticketNumber"), "title": t.get("title"), "company": name(t.get("companyID")),
            "queue": name(t.get("queueID")), "status": name(t.get("status")), "priority": name(t.get("priority"))}


def person_notes(notes):
    """Notes a person wrote, oldest first."""
    return sorted((n for n in notes if name(n.get("noteType")) not in SYSTEM_NOTES and n.get("createDateTime")), key=lambda n: n["createDateTime"])


def has_customer(ticket):
    """A ticket without a contact, or on the MSP's own company (always id 0), has no customer to answer."""
    if rid(ticket.get("companyID")) == 0:
        return False
    return bool(ticket["contactID"]) if "contactID" in ticket else None  # None: the field was not read


def reply(raw, now):
    notes = by(raw.get("notes"), "ticketID")
    for t in raw["tickets"]:
        last = (person_notes(notes[t["id"]]) or [None])[-1]
        who, since = ("nobody" if "notes" in raw else None), None
        if last:
            who = "customer" if last.get("createdByContactID") else "technician" if last.get("creatorResourceID") else None
            since = when(last["createDateTime"])
        # A reply by email can arrive without a contact on the note; the account's own status still says so.
        if who != "customer" and re.search(r"customer (has )?(replied|responded|updated)", name(t.get("status")) or "", re.I):
            who, since = "customer", when(t.get("lastActivityDate"))
        yield dict(ticket_base(t), has_customer_contact=has_customer(t), newest_note_by=who, waiting_hours=hours(since, now) if who == "customer" else 0 if who else None,
                   first_response_sent=bool(t.get("firstResponseDateTime")),
                   first_response_due_hours=hours(now, when(t.get("firstResponseDueDateTime"))))


def resolution(raw, now):
    notes, time = by(raw.get("notes"), "ticketID"), by(raw.get("time_entries"), "ticketID")
    for t in raw["tickets"]:
        done = when(t.get("completedDate"))
        noted = [when(n["createDateTime"]) for n in person_notes(notes[t["id"]])]
        before = [d for d in noted if not done or d <= done]
        touched = before + [when(t.get("createDate"))]
        last = max(filter(None, touched), default=None)
        quiet = hours(last, done) if "notes" in raw else None
        text = (t.get("resolution") or "").strip()
        yield dict(ticket_base(t), completed=t.get("completedDate"), resolution=text or None, resolution_words=len(text.split()),
                   notes_by_people=len(before) if "notes" in raw else None,
                   time_entries=len(time[t["id"]]) if "time_entries" in raw else None,
                   days_without_note_before_completion=None if quiet is None else round(quiet / 24, 1))


def billing(raw, now):
    contracts, tickets = index(raw.get("contracts")), index(raw.get("tickets"))
    tasks, projects = index(raw.get("tasks")), index(raw.get("projects"))
    for e in raw["time_entries"]:
        contract = contracts.get(rid(e.get("contractID")))
        parent = tickets.get(rid(e.get("ticketID"))) or projects.get(rid((tasks.get(rid(e.get("taskID"))) or {}).get("projectID")))
        worked, ended = when(e.get("dateWorked")), when((contract or {}).get("endDate"))
        # No contract at all cannot be past its end; a contract that was not read is not known.
        expired = False if not e.get("contractID") else None if not (worked and ended) else worked.date() > ended.date()
        done, bill = e.get("hoursWorked"), e.get("hoursToBill")
        yield {"id": e["id"], "company": name((parent or contract or {}).get("companyID")), "ticketNumber": (parent or {}).get("ticketNumber"),
               "summary": (parent or {}).get("title") or (parent or {}).get("projectName") or "Time entry %s" % e["id"],
               "date": (e.get("dateWorked") or "")[:10], "hours": done, "hours_to_bill": bill,
               "hours_not_billed": None if done is None or bill is None else round(max(0, done - bill), 2),
               "billable": None if e.get("isNonBillable") is None else not e["isNonBillable"],
               "contract_id": rid(e.get("contractID")), "contract_ended_before_entry": expired, "approved": bool(e.get("billingApprovalDateTime"))}


def hours_since(entries, start):
    """Hours worked on or after the contract start; entries without a date are left out."""
    dated = [(when(e.get("dateWorked")), e.get("hoursWorked") or 0) for e in entries]
    return round(sum(h for d, h in dated if d and (not start or d >= start)), 2)


def contract(raw, now):
    time, bought = by(raw.get("time_entries"), "contractID"), {str(k): v for k, v in (raw.get("block_hours") or {}).items()}
    for c in raw["contracts"]:
        start, end = when(c.get("startDate")), when(c.get("endDate"))
        kind = name(c.get("contractType"))
        # time is read for block contracts only, so for the others it is not known, not 0
        used = hours_since(time[c["id"]], start) if "time_entries" in raw and kind == "Block Hours" else None
        have = bought.get(str(c["id"])) or c.get("estimatedHours") or None
        yield {"id": c["id"], "name": c.get("contractName"), "company": name(c.get("companyID")), "type": kind, "end_date": c.get("endDate"),
               "days_to_end": (end.date() - now.date()).days if end else None, "renewed": bool(c.get("renewedContractID")),
               "block": kind == "Block Hours", "hours_used": used, "hours_bought": have,
               "hours_left": round(have - used, 2) if have and used is not None else None, "usage_pct": pct(used, have)}


def overdue(task, now):
    due = when(task.get("endDateTime"))
    done = task.get("completedDateTime") or name(task.get("status")) == "Complete"
    return bool(due) and not done and due.date() < now.date()


def project(raw, now):
    tasks = by(raw.get("tasks"), "projectID")
    for p in raw["projects"]:
        revenue = (p.get("laborEstimatedRevenue") or 0) + (p.get("projectCostsRevenue") or 0)
        cost = (p.get("laborEstimatedCosts") or 0) + (p.get("projectCostsBudget") or 0)
        late = sum(overdue(t, now) for t in tasks[p["id"]])
        end = when(p.get("endDateTime"))
        yield {"id": p["id"], "name": p.get("projectName"), "company": name(p.get("companyID")), "status": name(p.get("status")),
               "actual_hours": p.get("actualHours"), "estimated_hours": p.get("estimatedTime"),
               "hours_pct_of_estimate": pct(p.get("actualHours"), p.get("estimatedTime")),
               "planned_margin_pct": pct(revenue - cost, revenue) if revenue and cost else None,
               "overdue_tasks": late if "tasks" in raw else None, "days_past_end": (now.date() - end.date()).days if end else None}


def status_hours(text):
    """'954d 19h 22m' -> hours."""
    return sum(int(n) * {"d": 24, "h": 1, "m": 1 / 60}[u] for n, u in re.findall(r"(\d+)\s*([dhm])", text))


def target(t, done, due):
    """(met, hours late) for one target. A completed ticket with a due time and no done time missed it."""
    due, done = when(t.get(due)), when(t.get(done))
    if not due:
        return None, None
    return (False, None) if not done else (done <= due, max(0, hours(due, done)))


def history_facts(entries):
    """(owner changes, reopened, hours per status) from one ticket's history."""
    moves, reopened, spent = 0, False, defaultdict(float)
    for h in entries:
        detail = h.get("detail") or ""
        if h.get("action") == "Primary Resource Changed" and "from [none selected]" not in detail:
            moves += 1
        m = STATUS_LINE.search(detail) if h.get("action") == "Status Changed" else None
        if not m:
            continue
        old = m["old"].strip()
        if old == "Complete":
            reopened = True
        else:
            spent[old] += status_hours(m["time"])
    return moves, reopened, spent


def sla(raw, now):
    history = by(raw.get("history"), "ticketID")
    for t in raw["tickets"]:
        response, response_late = target(t, "firstResponseDateTime", "firstResponseDueDateTime")
        resolved, resolved_late = target(t, "resolvedDateTime", "resolvedDueDateTime")
        # history is read only for the tickets that missed; the others stay not known
        moves, reopened, spent = history_facts(history[t["id"]]) if t["id"] in history else (None, None, {})
        longest = max(spent, key=spent.get) if spent else None
        missed = None if response is None and resolved is None else response is False or resolved is False
        answered, closed = when(t.get("firstResponseDateTime")), when(t.get("resolvedDateTime"))
        yield dict(ticket_base(t), missed=missed, worst_late_hours=max((h for h in (response_late, resolved_late) if h is not None), default=None),
                   response_only_at_resolution=bool(answered) and answered == closed, first_response_met=response, first_response_late_hours=response_late, resolution_met=resolved,
                   resolution_late_hours=resolved_late, reassignments=moves, reopened=reopened, longest_status=longest,
                   longest_status_hours=round(spent[longest], 1) if longest else None)


KINDS = {f.__name__: f for f in (reply, resolution, billing, contract, project, sla)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("kind", choices=sorted(KINDS))
    ap.add_argument("--data", required=True)
    ap.add_argument("--now")
    a = ap.parse_args()
    now = when(a.now) if a.now else datetime.now(timezone.utc)
    with open(a.data) as f:
        raw = json.load(f)
    try:
        rows = list(KINDS[a.kind](raw, now))
    except KeyError as e:
        sys.exit("raw.json has no %s; copy the rows as query_entity returned them, with id" % e)
    json.dump({"rows": rows}, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
