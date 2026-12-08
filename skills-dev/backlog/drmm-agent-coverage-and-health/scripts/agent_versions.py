#!/usr/bin/env python3
"""Rank agent health findings for Agent Coverage and Health. Counts and order come from here.

Input (stdin or a path): JSON {"params": {"offline_days": 30, "now_ms": int}, "devices": [...]}
  device  hostname, site, device_type ("server"|"workstation"|other), online (bool),
          agent_version (str|null), last_seen_ms (int|null)
The latest release is NOT in the data. "Newest seen" is the highest version found in this scope.
Output: JSON {"coverage", "versions", "ranked", "last_known", "long_offline"}
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone


def vkey(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "")) or None


def main():
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params", {})
    now = p.get("now_ms") or int(datetime.now(tz=timezone.utc).timestamp() * 1000)
    limit = p.get("offline_days", 30)
    devs = raw["devices"]
    seen = sorted({vkey(d.get("agent_version")) for d in devs if vkey(d.get("agent_version"))}, reverse=True)
    newest = seen[0] if seen else None
    dist = Counter(d.get("agent_version") for d in devs if vkey(d.get("agent_version")))
    ranked, last_known, long_off, no_version = [], [], [], 0
    for d in devs:
        k = vkey(d.get("agent_version"))
        server = d.get("device_type") == "server"
        if d.get("online"):
            if k is None:
                no_version += 1
                reasons, tier = ["Online but no agent version reported"], 1 if server else 3
            else:
                behind = seen.index(k)
                if behind == 0:
                    continue
                reasons, tier = ["Agent is %d version(s) behind the newest seen in this scope" % behind, ], (1 if server and behind >= 2 else 2 if server else 3 if behind >= 2 else 4)
            ranked.append({"hostname": d["hostname"], "site": d.get("site"), "device_type": d.get("device_type"),
                           "agent_version": d.get("agent_version"), "tier": tier, "reasons": reasons})
        else:
            ls = d.get("last_seen_ms")
            days = round((now - ls) / 86400000, 1) if ls else None
            row = {"hostname": d["hostname"], "site": d.get("site"), "device_type": d.get("device_type"),
                   "agent_version": d.get("agent_version"), "offline_days": days}
            (long_off if days is not None and days > limit else last_known).append(row)
    key = lambda r: (r["tier"], 0 if r["device_type"] == "server" else 1, r["hostname"])
    ranked.sort(key=key)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    out = {"coverage": {"devices": len(devs), "online": sum(1 for d in devs if d.get("online")), "offline": sum(1 for d in devs if not d.get("online")),
                        "newest_version_seen": ".".join(map(str, newest)) if newest else None, "versions_seen": len(seen),
                        "online_without_version": no_version, "behind_online": len(ranked), "offline_days_limit": limit},
           "versions": [{"version": v, "devices": n} for v, n in sorted(dist.items(), key=lambda kv: vkey(kv[0]), reverse=True)],
           "ranked": ranked, "last_known": last_known, "long_offline": long_off}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
