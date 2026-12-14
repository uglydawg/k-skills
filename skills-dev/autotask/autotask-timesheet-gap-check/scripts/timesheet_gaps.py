#!/usr/bin/env python3
"""Find missing, short and late timesheet days in raw Autotask rows (very early alpha, 13 Dec 2026).

    python3 scripts/timesheet_gaps.py < raw.json

Input, rows exactly as `query_entity` returned them:
    {"params": {"start": "2026-12-01", "end": "2026-12-12", ...}, "resources": [...], "time_entries": [...]}
Params: start, end (required, inclusive), workdays ([0-4], Monday is 0), holidays ([]), min_hours (6),
late_days (2), timezone ("UTC"), top (25), people_ids ([], people the user named).
time_entries should start 28 days before `start`: a person counts as someone who logs time when they have
any entry in what was read, or when they are in people_ids. The others are only counted.
"""
import json
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

LEAVE = {"VacationTime", "SickTime", "PaidTimeOff", "PersonalTime"}


def rid(v):
    return v.get("id", v.get("value")) if isinstance(v, dict) else v


def label(v):
    return (v.get("label") or v.get("name")) if isinstance(v, dict) else v


def day(text):
    """dateWorked and hireDate are dates stored as midnight UTC; a time zone must not move them."""
    return date.fromisoformat(text[:10])


def verdict(days, logging, missing_people, gaps):
    if not days:
        return "no_days", None
    if not logging:
        return "nobody_logs", None
    if missing_people:
        return "missing", "🔴"
    return ("small_gaps", "🟠") if gaps else ("clear", "🟢")


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(sys.stdin)
    p = dict({"workdays": [0, 1, 2, 3, 4], "holidays": [], "min_hours": 6, "late_days": 2, "timezone": "UTC", "top": 25, "people_ids": []}, **raw.get("params", {}))
    if "start" not in p or "end" not in p:
        sys.exit("params need start and end, as YYYY-MM-DD")
    start, end, zone = day(p["start"]), day(p["end"]), ZoneInfo(p["timezone"])
    now = datetime.fromisoformat(raw["now"].replace("Z", "+00:00")) if raw.get("now") else datetime.now(timezone.utc)
    end = min(end, now.astimezone(zone).date() - timedelta(days=1))  # today is not over yet
    skip = {day(h) for h in p["holidays"]}
    days = [d for d in (start + timedelta(days=i) for i in range((end - start).days + 1)) if d.weekday() in p["workdays"] and d not in skip]

    entries = defaultdict(list)
    for e in raw["time_entries"]:
        entries[rid(e.get("resourceID"))].append(e)
    people = [r for r in raw["resources"] if r.get("isActive") and label(r.get("licenseType")) != "API User"]
    logging = [r for r in people if r["id"] in entries or r["id"] in p["people_ids"]]  # a named person is checked even without any entry

    rows, totals = [], Counter()
    for r in logging:
        hours, leave, late, blank, in_window = defaultdict(float), set(), [], 0, 0
        for e in entries[r["id"]]:
            worked = day(e["dateWorked"])
            if not start <= worked <= end:
                continue
            in_window += 1
            hours[worked] += e.get("hoursWorked") or 0
            if label(e.get("timeEntryType")) in LEAVE:
                leave.add(worked)
                continue
            blank += not (e.get("summaryNotes") or "").strip()
            created = datetime.fromisoformat(e["createDateTime"].replace("Z", "+00:00")).astimezone(zone).date()
            if (created - worked).days > p["late_days"]:
                late.append((created - worked).days)
        hired = day(r["hireDate"]) if r.get("hireDate") else start
        mine = [d for d in days if d >= hired]
        missing = [d for d in mine if d not in hours]
        short = [d for d in mine if d in hours and d not in leave and hours[d] < p["min_hours"]]
        row = {"id": r["id"], "name": ("%s %s" % (r.get("firstName") or "", r.get("lastName") or "")).strip(), "working_days": len(mine),
               "missing_days": len(missing), "missing": [d.isoformat() for d in missing], "short_days": len(short),
               "short": [{"date": d.isoformat(), "hours": round(hours[d], 2)} for d in short], "leave_days": len(leave & set(mine)),
               "entries": in_window, "late_entries": len(late), "latest_by_days": max(late, default=0), "blank_summaries": blank,
               "hours": round(sum(hours.values()), 2)}
        rows.append(row)
        for k in ("missing_days", "short_days", "late_entries", "blank_summaries", "entries"):
            totals[k] += row[k]
    gaps = sorted((x for x in rows if x["missing_days"] or x["short_days"] or x["late_entries"] or x["blank_summaries"]),
                  key=lambda x: (-x["missing_days"], -x["short_days"], -x["late_entries"], -x["blank_summaries"], x["name"].casefold()))
    missing_people = sum(1 for x in rows if x["missing_days"])
    code, color = verdict(days, logging, missing_people, gaps)
    by_day = {d.isoformat(): sum(d.isoformat() in x["missing"] for x in rows) for d in days}
    json.dump({"verdict": {"code": code, "color": color},
               "window": {"start": start.isoformat(), "end": end.isoformat(), "working_days": len(days)},
               "people": {"checked": len(logging), "with_gaps": len(gaps), "with_missing_days": missing_people,
                          "active_without_any_entry": len(people) - len(logging),
                          "left_out_api_or_inactive": len(raw["resources"]) - len(people)},
               "read": {"entries": len(raw["time_entries"])},
               "totals": dict(totals), "rows": gaps[:p["top"]], "rows_cut": max(0, len(gaps) - p["top"]),
               "days_most_missed": {d: n for d, n in by_day.items() if len(rows) > 3 and n > len(rows) / 2}}, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
