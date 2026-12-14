#!/usr/bin/env python3
"""Propose queue, issue type, owner and priority for new Autotask tickets. Matching and counting are done here.

Input (stdin or a path): JSON {"params": {...}, "now": ISO time, "priorities": [labels, highest first], "tickets": [...], "history": [...]}
  params   escalate_at (urgency signals needed to propose one step up; default 2), urgent_words (list), min_similarity (default 0.34),
           min_support (similar tickets needed before anything is proposed; default 2)
  ticket   number, title, description, company, status, priority, queue, issue_type, sub_issue_type, owner, ci (str|null),
           device_online (bool|null), due (ISO|null)
  history  number, company, title, queue, issue_type, sub_issue_type, owner, is_open (bool), resolution (str|null), ci (str|null)
Output: JSON {"coverage", "proposals"}
Proposals only; nothing here writes. Values come from the account's own history, never from a fixed list.
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone

STOP = set("the and for with from that this have has not are was were but you your our can cant cannot please need help issue problem ticket".split())
URGENT = ["down", "outage", "ransomware", "encrypted", "breach", "hacked", "phishing", "all users", "everyone", "cannot log in", "can't log in", "no internet"]


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9']{3,}", (s or "").lower()) if w not in STOP}


def sim(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def when(s):
    if not s:
        return None
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def majority(values, support_needed):
    vals = [v for v in values if v]
    if not vals:
        return None
    (top, n), = Counter(vals).most_common(1)
    return {"value": top, "support": n, "of": len(vals)} if n >= support_needed else None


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
    esc = p.get("escalate_at", 2)
    # Extra words are added to the built-in list; none are hidden (as SKILL.md says).
    words = list(dict.fromkeys(w.lower() for w in URGENT + list(p.get("urgent_words", []))))
    min_sim = p.get("min_similarity", 0.34)
    min_sup = p.get("min_support", 2)
    prios = raw.get("priorities", [])
    hist = raw.get("history", [])
    hist_tok = [(h, tokens(h["title"])) for h in hist]
    proposals = []
    for t in raw["tickets"]:
        # History rows carry titles only, so compare title with title; the description still feeds the urgency words below.
        tt = tokens(t["title"])
        similar = []
        for h, ht in hist_tok:
            if h["company"] != t["company"] or h["number"] == t["number"]:
                continue
            s = sim(tt, ht)
            if t.get("ci") and h.get("ci") == t["ci"]:
                s = max(s, min_sim)
            if s >= min_sim:
                similar.append((s, h))
        similar.sort(key=lambda x: -x[0])
        hs = [h for _, h in similar]
        resolved = [h for h in hs if not h.get("is_open")]
        text = (t["title"] + " " + (t.get("description") or "")).lower()
        signals = []
        hit = [w for w in words if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", text)]
        if hit:
            signals.append("Words that point to an outage or security event: " + ", ".join(hit[:3]))
        if t.get("device_online") is False:
            signals.append("The linked device is offline in Datto RMM")
        same_ci_open = [h for h in hist if t.get("ci") and h.get("ci") == t["ci"] and h.get("is_open") and h["company"] == t["company"]]
        if len(same_ci_open) >= 2:
            signals.append("%d other open tickets on the same device" % len(same_ci_open))
        due = when(t.get("due"))
        if due and (due - now).total_seconds() <= 86400:
            signals.append("Due within 24 hours or already past due")
        prop = {"queue": majority([h["queue"] for h in resolved], min_sup), "issue_type": majority([h["issue_type"] for h in resolved], min_sup),
                "sub_issue_type": majority([h["sub_issue_type"] for h in resolved], min_sup), "owner": majority([h["owner"] for h in resolved], min_sup)}
        priority = None
        if t["priority"] in prios and len(signals) >= esc:
            i = prios.index(t["priority"])
            if i > 0:
                priority = {"from": t["priority"], "to": prios[i - 1], "signals": len(signals)}
        sources = [{"number": h["number"], "score": round(s, 2), "resolution": (h.get("resolution") or "")[:200]} for s, h in similar if not h.get("is_open") and h.get("resolution")][:3]
        agree = [x["support"] / x["of"] for x in prop.values() if x]
        if len(resolved) >= 3 and agree and min(agree) >= 0.7:
            conf = "high"
        elif len(resolved) >= 2 and agree and min(agree) >= 0.6:
            conf = "medium"
        else:
            conf = "low"
        proposals.append({"number": t["number"], "title": t["title"], "company": t["company"], "current": {k: t.get(k) for k in ("queue", "issue_type", "sub_issue_type", "owner", "priority")},
                          "similar_found": len(similar), "similar_resolved": len(resolved), "proposed": prop, "proposed_priority": priority,
                          "urgency_signals": signals, "first_step_sources": sources, "confidence": conf})
    out = {"coverage": {**as_of(now, p.get("timezone")), "tickets": len(raw["tickets"]), "history_rows": len(hist), "min_similarity": min_sim, "min_support": min_sup, "escalate_at": esc},
           "proposals": proposals}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
