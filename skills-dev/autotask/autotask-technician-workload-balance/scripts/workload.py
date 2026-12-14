#!/usr/bin/env python3
"""Open work per technician from raw Autotask rows (very early alpha, 13 Dec 2026).

    python3 scripts/workload.py < raw.json

Input, rows exactly as `query_entity` returned them:
    {"params": {}, "resources": [...], "tickets": [open tickets], "tasks": [open project tasks]}
Params: heavy_factor (1.5, times the median ticket count), min_tickets (5, never heavy below this),
horizon_days (14), hours_per_day (6), workdays ([0-4]), timezone (UTC), top (25).
"""
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from statistics import median
from zoneinfo import ZoneInfo


def rid(v):
    return v.get("id", v.get("value")) if isinstance(v, dict) else v


def label(v):
    return (v.get("label") or v.get("name")) if isinstance(v, dict) else v


def when(v):
    return datetime.fromisoformat(v.replace("Z", "+00:00")) if v else None


def verdict(any_work, heavy, ownerless):
    if not any_work:
        return "no_work", None
    if heavy:
        return "heavy", "🔴"
    return ("unassigned", "🟠") if ownerless else ("balanced", "🟢")


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(sys.stdin)
    p = dict({"heavy_factor": 1.5, "min_tickets": 5, "horizon_days": 14, "hours_per_day": 6, "workdays": [0, 1, 2, 3, 4], "timezone": "UTC", "top": 25}, **raw.get("params", {}))
    now = when(raw["now"]) if raw.get("now") else datetime.now(timezone.utc)
    today = now.astimezone(ZoneInfo(p["timezone"])).date()  # task end dates are dates stored as midnight UTC, so only today moves
    horizon = [today + timedelta(days=i) for i in range(p["horizon_days"])]
    capacity = p["hours_per_day"] * sum(d.weekday() in p["workdays"] for d in horizon)
    people = {r["id"]: r for r in raw["resources"]}

    work = defaultdict(lambda: {"tickets": [], "tasks": []})
    for kind in ("tickets", "tasks"):
        for x in raw[kind]:
            work[rid(x.get("assignedResourceID"))][kind].append(x)

    def summary(w):
        out = Counter(open_tickets=len(w["tickets"]), open_tasks=len(w["tasks"]))
        created = [when(t["createDate"]) for t in w["tickets"] if t.get("createDate")]
        out["overdue_tickets"] = sum(1 for t in w["tickets"] if t.get("dueDateTime") and when(t["dueDateTime"]) < now)
        for t in w["tasks"]:
            due, left = when(t.get("endDateTime")), t.get("remainingHours")
            bucket = "no_date" if not due else "overdue" if due.date() < today else "due" if due.date() <= horizon[-1] else "later"
            out[bucket + "_tasks"] += 1
            out[bucket + "_task_hours"] += left or 0
            out["tasks_without_hours"] += left is None
        keys = ("open_tickets", "overdue_tickets", "open_tasks", "overdue_tasks", "overdue_task_hours", "due_tasks", "due_task_hours", "no_date_tasks", "tasks_without_hours")
        return dict({k: round(out[k], 1) for k in keys}, oldest_ticket_days=(now - min(created)).days if created else None)

    rows, stranded = [], []
    for i, w in work.items():
        if i is None:
            continue
        r = people.get(i)
        own = next(label(x["assignedResourceID"]) for x in w["tickets"] + w["tasks"])
        row = dict({"id": i, "name": own or (r and "%s %s" % (r.get("firstName"), r.get("lastName"))) or "Resource %s" % i}, **summary(w))
        (rows if r and r.get("isActive") else stranded).append(row)
    counts = [x["open_tickets"] for x in rows if x["open_tickets"]]
    mid = median(counts) if counts else None
    limit = max(p["min_tickets"], p["heavy_factor"] * (mid or 0))
    for x in rows:
        x["why"] = [w for w, hit in (("tickets", len(counts) > 1 and x["open_tickets"] >= limit), ("task_hours", x["due_task_hours"] > capacity)) if hit]
    rows.sort(key=lambda x: (-len(x["why"]), -x["open_tickets"], -x["due_task_hours"], -x["open_tasks"], x["name"].casefold()))
    heavy, nobody = [x for x in rows if x["why"]], summary(work[None])
    code, color = verdict(raw["tickets"] or raw["tasks"], heavy, nobody["open_tickets"] or nobody["open_tasks"] or stranded)
    humans = sum(1 for r in people.values() if r.get("isActive") and label(r.get("licenseType")) != "API User")
    by_queue = Counter(label(t.get("queueID")) or "No queue" for t in work[None]["tickets"])
    json.dump({"verdict": {"code": code, "color": color},
               "read": {"tickets": len(raw["tickets"]), "tasks": len(raw["tasks"])},
               "people": {"with_open_work": len(rows), "heavy": len(heavy), "active_without_open_work": humans - sum(1 for x in rows if label(people[x["id"]].get("licenseType")) != "API User")},
               "heavy_from": {"median_tickets": mid, "tickets": limit, "task_hours_due": capacity, "horizon_end": horizon[-1].isoformat()},
               "rows": rows[:p["top"]], "rows_cut": max(0, len(rows) - p["top"]),
               "unassigned": dict(nobody, tickets_by_queue=dict(by_queue.most_common(10))),
               "owner_inactive_or_unknown": stranded}, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
