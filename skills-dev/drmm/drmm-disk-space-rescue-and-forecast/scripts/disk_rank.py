#!/usr/bin/env python3
"""Rank volumes for Disk Space Rescue and Forecast. Counts and order come from here, not the model.

Input (stdin or a path): JSON {"params": {...}, "volumes": [...]}.
  params  disk_warn (10), disk_critical (5), disk_full_days (14), persistent_days (3), open_days (7), now_ms
  volume  hostname, site, device_type ("server"|"workstation"|other), online (bool), volume, size, free (bytes),
          alert_times_ms [epoch ms of disk alerts], open_since_ms (epoch ms or null),
          days_to_full (number or null: only when a source gave two points or a predicted date)

Output: JSON {"coverage": {...}, "ranked": [...], "last_known": [...], "healthy": n}
"""
import json
import sys
from datetime import datetime, timezone

DEFAULTS = {"disk_warn": 10.0, "disk_critical": 5.0, "disk_full_days": 14.0, "persistent_days": 3, "open_days": 7}


def day(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).date()


def classify(v, p):
    size, free = v.get("size") or 0, v.get("free")
    if not size or free is None:
        return None
    pct = 100.0 * free / size
    alert_days = len({day(t) for t in v.get("alert_times_ms") or []})
    since = v.get("open_since_ms")
    open_days = (p["now_ms"] - since) / 86400000 if since else 0
    dtf = v.get("days_to_full")
    reasons = []
    if pct < p["disk_critical"]:
        reasons.append("below critical")
    if dtf is not None and dtf <= p["disk_full_days"]:
        reasons.append("projected full within %g days" % p["disk_full_days"])
    persistent = pct < p["disk_warn"] and (alert_days >= p["persistent_days"] or open_days > p["open_days"])
    if persistent:
        reasons.append("disk alerts on %d days / open %.0f days" % (alert_days, open_days))
    if reasons:
        tier = 1
    elif pct < p["disk_warn"]:
        tier, reasons = 2, ["below warn"]
    else:
        return {"tier": 0, "free_pct": round(pct, 1)}
    return {"tier": tier, "free_pct": round(pct, 1), "alert_days": alert_days, "open_days": round(open_days, 1), "reasons": reasons}


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {**DEFAULTS, **raw.get("params", {})}
    p.setdefault("now_ms", int(datetime.now(tz=timezone.utc).timestamp() * 1000))
    ranked, last_known, healthy, no_data = [], [], 0, 0
    devices = set()
    for v in raw["volumes"]:
        devices.add(v["hostname"])
        c = classify(v, p)
        if c is None:
            no_data += 1
            continue
        row = {k: v.get(k) for k in ("hostname", "site", "device_type", "volume", "size", "free", "days_to_full")}
        row.update(c)
        if c["tier"] == 0:
            healthy += 1
        elif v.get("online"):
            ranked.append(row)
        else:
            last_known.append(row)
    key = lambda r: (r["tier"], 0 if r["device_type"] == "server" else 1,
                     r["days_to_full"] if r["days_to_full"] is not None else 1e9, r["free_pct"])
    ranked.sort(key=key)
    last_known.sort(key=key)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    out = {
        "coverage": {"devices": len(devices), "volumes": len(raw["volumes"]), "volumes_without_size": no_data,
                     "findings_online": len(ranked), "findings_last_known": len(last_known),
                     "healthy_volumes": healthy, "params": {k: p[k] for k in DEFAULTS}},
        "ranked": ranked,
        "last_known": last_known,
    }
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
