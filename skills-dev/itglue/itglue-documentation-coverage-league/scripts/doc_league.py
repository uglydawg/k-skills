#!/usr/bin/env python3
"""Rank organisations by documentation for the Documentation Coverage League. All counting is done here.

Input (stdin or a path): JSON {"params": {"stale_months": 12, "now_ms": int}, "orgs_total": int|null, "orgs": [...]}
  org  name, active (bool|null), documents (int), configurations (int), newest_update_ms (int|null),
       read_complete (bool: false when the read for this org was capped or timed out)
Output: JSON {"coverage", "most", "none", "stale", "partial"}
"""
import json
import sys
from datetime import datetime, timezone


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {"stale_months": 12, **raw.get("params", {})}
    now = p.get("now_ms") or int(datetime.now(tz=timezone.utc).timestamp() * 1000)
    cutoff = now - int(p["stale_months"] * 30.4375 * 86400000)
    rows, partial = [], []
    for o in raw["orgs"]:
        if not o.get("read_complete", True):
            partial.append(o["name"])
        total = (o.get("documents") or 0) + (o.get("configurations") or 0)
        newest = o.get("newest_update_ms")
        rows.append({"org": o["name"], "documents": o.get("documents") or 0, "configurations": o.get("configurations") or 0, "total": total,
                     "newest_update_ms": newest, "age_days": round((now - newest) / 86400000) if newest else None,
                     "none": total == 0, "stale": bool(total) and (newest is None or newest < cutoff), "complete": o.get("read_complete", True)})
    most = sorted((r for r in rows if r["total"] > 0), key=lambda r: (-r["total"], r["org"]))
    for i, r in enumerate(most, 1):
        r["rank"] = i
    none = sorted((r for r in rows if r["none"]), key=lambda r: r["org"])
    stale = sorted((r for r in rows if r["stale"]), key=lambda r: (-(r["age_days"] if r["age_days"] is not None else 10**9), r["org"]))
    out = {"coverage": {"orgs_read": len(rows), "orgs_total": raw.get("orgs_total"), "orgs_partial": len(partial),
                        "with_none": len(none), "stale": len(stale), "stale_months": p["stale_months"], "documents": sum(r["documents"] for r in rows),
                        "configurations": sum(r["configurations"] for r in rows)},
           "most": most, "none": none, "stale": stale, "partial": partial}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
