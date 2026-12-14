#!/usr/bin/env python3
"""Find repeat contacts and likely duplicate tickets in Autotask. Grouping and counting are done here.

Input (stdin or a path): JSON {"params": {...}, "now": ISO time, "tickets": [...], "cap": int|null}
  params  window_days (default 30), repeat_threshold (default 3), similarity (default 0.5), dup_window_days (default 7), open_threshold (default 3)
  ticket  number, title, company, contact (str|null), ci (str|null), status, is_open (bool), created, owner (str|null), note_count (int)
Output: JSON {"coverage", "repeat_contacts", "open_load", "duplicate_groups"}
Companies are never mixed: a group never holds tickets from two customers. Nothing here writes or merges.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

STOP = set("the and for with from that this have has not are was were but you your our can cant cannot please need help issue problem ticket".split())


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9']{3,}", (s or "").lower()) if w not in STOP}


def sim(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def when(s):
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


class UF:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def clusters(items, same):
    uf = UF(len(items))
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if same(items[i], items[j]):
                uf.union(i, j)
    g = defaultdict(list)
    for i, t in enumerate(items):
        g[uf.find(i)].append(t)
    return [sorted(v, key=lambda t: t["created"]) for v in g.values() if len(v) > 1]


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
    win = p.get("window_days", 30)
    thr = p.get("repeat_threshold", 3)
    s_min = p.get("similarity", 0.5)
    dwin = p.get("dup_window_days", 7)
    othr = p.get("open_threshold", 3)
    tickets = raw["tickets"]
    for t in tickets:
        t["_tok"] = tokens(t["title"])
        t["_when"] = when(t["created"])

    repeat = []
    by_contact = defaultdict(list)
    for t in tickets:
        if t.get("contact") and (now - t["_when"]).days <= win:
            by_contact[(t["company"], t["contact"])].append(t)
    for (co, who), ts in by_contact.items():
        same = lambda a, b: sim(a["_tok"], b["_tok"]) >= s_min or (a.get("ci") and a.get("ci") == b.get("ci"))
        uf = UF(len(ts))
        for i in range(len(ts)):
            for j in range(i + 1, len(ts)):
                if same(ts[i], ts[j]):
                    uf.union(i, j)
        g = defaultdict(list)
        for i, t in enumerate(ts):
            g[uf.find(i)].append(t)
        for v in g.values():
            if len(v) >= thr:
                v.sort(key=lambda t: t["created"])
                repeat.append({"company": co, "contact": who, "count": len(v), "window_days": win,
                               "tickets": [{"number": t["number"], "title": t["title"], "created": t["created"], "open": t["is_open"]} for t in v],
                               "same_device": len({t.get("ci") for t in v if t.get("ci")}) == 1 and all(t.get("ci") for t in v)})
    repeat.sort(key=lambda r: (-r["count"], r["company"], r["contact"]))

    load = Counter()
    for t in tickets:
        if t["is_open"] and t.get("contact"):
            load[(t["company"], t["contact"])] += 1
    open_load = [{"company": c, "contact": w, "open": n} for (c, w), n in load.most_common() if n >= othr]

    groups = []
    by_co = defaultdict(list)
    for t in tickets:
        if t["is_open"]:
            by_co[t["company"]].append(t)
    for co, ts in by_co.items():
        def same(a, b):
            if abs((a["_when"] - b["_when"]).days) > dwin:
                return False
            if a.get("ci") and b.get("ci") and a["ci"] != b["ci"]:
                return False  # different devices: same template title, separate problems
            s = sim(a["_tok"], b["_tok"])
            return s >= s_min or (a.get("ci") and a.get("ci") == b.get("ci") and s >= s_min / 2)
        for grp in clusters(ts, same):
            keeper = sorted(grp, key=lambda t: (t.get("owner") is None, -t.get("note_count", 0), t["created"]))[0]
            groups.append({"company": co, "keep": keeper["number"], "merge": [t["number"] for t in grp if t is not keeper],
                           "tickets": [{"number": t["number"], "title": t["title"], "contact": t.get("contact"), "owner": t.get("owner"), "created": t["created"], "notes": t.get("note_count", 0)} for t in grp],
                           "distinct_devices": len({t.get("ci") for t in grp if t.get("ci")}),
                           "reason": "Similar titles within %d days%s" % (dwin, " and the same device" if len({t.get("ci") for t in grp}) == 1 and grp[0].get("ci") else "")})
    groups.sort(key=lambda g: (-len(g["tickets"]), g["company"]))
    cap = raw.get("cap")
    out = {"coverage": {**as_of(now, p.get("timezone")), "tickets_read": len(tickets), "read_cap": cap, "cap_reached": bool(cap and len(tickets) >= cap), "window_days": win, "repeat_threshold": thr,
                        "similarity": s_min, "dup_window_days": dwin, "open_threshold": othr},
           "repeat_contacts": repeat, "open_load": open_load, "duplicate_groups": groups}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
