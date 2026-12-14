#!/usr/bin/env python3
"""Rank open Autotask tickets that have gone quiet. Counting and ranking are done here.

Input (stdin or a path): JSON {"params": {...}, "now": ISO time, "priorities": [labels, highest first], "tickets": [...], "cap": int|null}
  params  quiet_days (default 3), waiting_days (default 2, for tickets waiting on a customer or vendor),
          waiting_customer_words, waiting_vendor_words, customer_replied_words (lists matched in the status label; replied is checked first)
  ticket  number, title, company, status, priority, owner (str|null), created, last_activity, due (ISO|null), is_complete (bool),
          last_note_by ("customer"|"technician"|"system"|null), last_note_excerpt (str|null)
Output: JSON {"coverage", "items", "by_kind", "by_owner", "by_company"}
Nothing here writes. Every item says who a nudge would go to; the draft text is the model's, a technician posts it.
"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone

REPLIED = ["customer replied", "customer responded", "customer updated", "client replied", "customer reply received", "customer response received"]
CUSTOMER = ["waiting customer", "waiting on customer", "waiting for customer", "customer response", "customer reply", "client"]
VENDOR = ["vendor", "supplier", "third party", "third-party"]
KIND_ORDER = {"customer_waiting_on_us": 0, "unassigned": 1, "overdue": 2, "waiting_vendor": 3, "waiting_customer": 4, "owner_silent": 5}


def when(s):
    if not s:
        return None
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def as_of(now, zone):
    """Header time in the chosen zone. Falls back to UTC and says so."""
    note = None
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo(zone or "UTC")
    except Exception:
        tz, note = timezone.utc, "zone %r not found, showing UTC" % zone
    d = now.astimezone(tz)
    s = "%d %s %d %s %s" % (d.day, d.strftime("%b"), d.year, d.strftime("%H:%M"), d.tzname())
    return {"as_of": s, "timezone": getattr(tz, "key", "UTC"), **({"timezone_note": note} if note else {})}


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params", {})
    now = when(raw["now"])
    quiet = p.get("quiet_days", 3)
    wait_days = p.get("waiting_days", 2)
    cw = [w.lower() for w in p.get("waiting_customer_words", CUSTOMER)]
    cr = [w.lower() for w in p.get("customer_replied_words", REPLIED)]
    vw = [w.lower() for w in p.get("waiting_vendor_words", VENDOR)]
    prios = raw.get("priorities", [])
    items = []
    skipped_complete = 0
    for t in raw["tickets"]:
        if t.get("is_complete"):
            skipped_complete += 1
            continue
        la = when(t.get("last_activity")) or when(t.get("created"))
        days = (now - la).total_seconds() / 86400
        status = (t.get("status") or "").lower()
        due = when(t.get("due"))
        overdue = bool(due and due < now)
        if any(w in status for w in cr):
            kind, nudge_to, limit = "customer_waiting_on_us", (t.get("owner") or "the queue"), quiet
        elif any(w in status for w in cw):
            kind, nudge_to, limit = "waiting_customer", "the customer contact", wait_days
        elif any(w in status for w in vw):
            kind, nudge_to, limit = "waiting_vendor", "the vendor", wait_days
        elif t.get("last_note_by") == "customer":
            kind, nudge_to, limit = "customer_waiting_on_us", (t.get("owner") or "the queue"), quiet
        elif not t.get("owner"):
            kind, nudge_to, limit = "unassigned", "the queue", quiet
        else:
            kind, nudge_to, limit = "owner_silent", t["owner"], quiet
        if days < limit and not (overdue and days >= 1):
            continue
        if overdue and kind in ("owner_silent",):
            kind = "overdue"
        items.append({"number": t["number"], "title": t["title"], "company": t["company"], "status": t["status"], "priority": t["priority"],
                      "owner": t.get("owner"), "days_quiet": round(days, 1), "overdue": overdue, "kind": kind, "nudge_to": nudge_to,
                      "last_note_by": t.get("last_note_by"), "last_note_excerpt": (t.get("last_note_excerpt") or "")[:200]})
    pr = {l: i for i, l in enumerate(prios)}
    items.sort(key=lambda i: (KIND_ORDER[i["kind"]], pr.get(i["priority"], 99), -i["days_quiet"], i["number"]))
    cap = raw.get("cap")
    out = {"coverage": {**as_of(now, p.get("timezone")), "tickets_read": len(raw["tickets"]), "open_checked": len(raw["tickets"]) - skipped_complete, "read_cap": cap,
                        "cap_reached": bool(cap and len(raw["tickets"]) >= cap), "quiet_days": quiet, "waiting_days": wait_days, "quiet_items": len(items)},
           "items": items,
           "by_kind": dict(Counter(i["kind"] for i in items)),
           "by_owner": dict(Counter((i["owner"] or "Unassigned") for i in items).most_common()),
           "by_company": dict(Counter(i["company"] for i in items).most_common())}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
