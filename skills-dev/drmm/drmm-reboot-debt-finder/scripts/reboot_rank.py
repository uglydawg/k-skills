#!/usr/bin/env python3
"""Rank devices waiting on a restart for Reboot Debt Finder. Counts and order come from here, not the model.

Input (stdin or a path): JSON {"params": {...}, "devices": [...]}.
  params  window_set (bool), window_open_now (bool|null), now_ms
  device  hostname, site, device_type ("server"|"workstation"|other), online (bool),
          reboot_required (bool), patch_status (str|null), over_30_days (bool),
          logged_on_user (str|null), patch_alert_times_ms [epoch ms of open patch alerts]

Output: JSON {"coverage": {...}, "ranked": [...], "by_site": [...], "last_known": [...]}
"""
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone

BEHIND = {"InstallError", "ApprovedPending"}


def tier(d):
    server = d.get("device_type") == "server"
    behind = (d.get("patch_status") in BEHIND)
    long_run = bool(d.get("over_30_days"))
    if server and (behind or long_run):
        return 1, "Server; " + ("patches pending or failing" if behind else "no restart in 30+ days")
    if server:
        return 2, "Server; restart pending"
    if long_run:
        return 3, "Workstation; no restart in 30+ days"
    return 4, "Workstation; restart pending"


def can_restart(d, p):
    if d.get("device_type") == "server":
        return "Needs your window" if not (p.get("window_set") and p.get("window_open_now")) else "Confirm window in chat"
    if d.get("logged_on_user"):
        return "User logged on: ask via notification"
    if not p.get("window_set") or p.get("window_open_now") is None:
        return "Window not known"
    return "Outside your window" if p["window_open_now"] is False else "Can restart now"


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params", {})
    now = p.get("now_ms") or int(datetime.now(tz=timezone.utc).timestamp() * 1000)
    ranked, last_known, clear, unknown = [], [], 0, 0
    sites = defaultdict(lambda: {"servers": 0, "workstations": 0})
    for d in raw["devices"]:
        if d.get("reboot_required") is None:
            unknown += 1
            continue
        if not d["reboot_required"]:
            clear += 1
            continue
        t, why = tier(d)
        times = d.get("patch_alert_times_ms") or []
        oldest = min(times) if times else None
        row = {"hostname": d["hostname"], "site": d.get("site"), "device_type": d.get("device_type"),
               "tier": t, "why": why, "patch_status": d.get("patch_status"),
               "oldest_patch_alert_days": round((now - oldest) / 86400000, 1) if oldest else None}
        if d.get("online"):
            row["can_restart"] = can_restart(d, p)
            ranked.append(row)
            key = "servers" if d.get("device_type") == "server" else "workstations"
            sites[d.get("site") or "unknown"][key] += 1
        else:
            last_known.append(row)
    sortkey = lambda r: (r["tier"], -(r["oldest_patch_alert_days"] or 0), r["hostname"])
    ranked.sort(key=sortkey)
    last_known.sort(key=sortkey)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    by_site = [{"site": s, **v, "total": v["servers"] + v["workstations"]} for s, v in sites.items()]
    by_site.sort(key=lambda r: (-r["servers"], -r["total"], r["site"]))
    out = {"coverage": {"devices": len(raw["devices"]), "waiting_online": len(ranked), "waiting_offline": len(last_known),
                        "no_restart_pending": clear, "restart_unknown": unknown, "window_set": bool(p.get("window_set"))},
           "ranked": ranked, "by_site": by_site, "last_known": last_known}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
