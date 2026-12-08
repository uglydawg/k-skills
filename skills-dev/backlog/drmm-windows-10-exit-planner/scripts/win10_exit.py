#!/usr/bin/env python3
"""Classify Windows 10 devices for the Windows 10 Exit Planner. Counts and order come from here.

Input (stdin or a path): JSON {"devices": [...]}
  device  hostname, site, device_type ("server"|"workstation"|other), online (bool), os (str),
          ram_bytes (int|null), cores (int|null), system_disk_bytes (int|null),
          readiness ("ready"|"blocked"|null: only when a readiness Component result exists), readiness_reason (str|null)
Windows 11 minimums used from the audit: 4 GB RAM, 2 cores, 64 GB storage. TPM, Secure Boot and the CPU support list
are NOT in the device record, so they are only known through a readiness result. Windows Server is out of scope.
Output: JSON {"coverage", "ranked", "last_known", "by_site", "by_blocker"}
"""
import json
import sys
from collections import Counter, defaultdict

GB = 1024 ** 3


def is_win10(d):
    o = (d.get("os") or "").lower()
    return "windows 10" in o and "server" not in o


def classify(d):
    blockers = []
    if d.get("ram_bytes") is not None and d["ram_bytes"] < 4 * GB * 0.9:
        blockers.append("Less than 4 GB memory")
    if d.get("cores") is not None and d["cores"] < 2:
        blockers.append("Fewer than 2 cores")
    if d.get("system_disk_bytes") is not None and d["system_disk_bytes"] < 64 * GB * 0.9:
        blockers.append("System disk under 64 GB")
    if d.get("readiness") == "blocked":
        blockers.append(d.get("readiness_reason") or "Readiness check says blocked")
    if blockers:
        return "blocked", blockers
    if d.get("readiness") == "ready":
        return "ready", []
    return "not_known", ["TPM, Secure Boot and CPU support are not in the device record"]


def main():
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    ranked, last_known, other_os = [], [], 0
    by_site, blocker_count = defaultdict(Counter), Counter()
    for d in raw["devices"]:
        if not is_win10(d):
            other_os += 1
            continue
        state, why = classify(d)
        row = {"hostname": d["hostname"], "site": d.get("site"), "device_type": d.get("device_type"), "os": d.get("os"), "state": state, "reasons": why}
        if d.get("online"):
            ranked.append(row)
            by_site[d.get("site") or "unknown"][state] += 1
            if state == "blocked":
                for w in why:
                    blocker_count[w] += 1
        else:
            last_known.append(row)
    order = {"blocked": 0, "not_known": 1, "ready": 2}
    # Order the moves: devices that can move now first, then unknown, then blocked (replace).
    move = {"ready": 0, "not_known": 1, "blocked": 2}
    key = lambda r: (move[r["state"]], r["site"] or "", r["hostname"])
    ranked.sort(key=key)
    last_known.sort(key=key)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    out = {"coverage": {"devices": len(raw["devices"]), "windows_10_online": len(ranked), "windows_10_offline": len(last_known), "not_windows_10": other_os,
                        "ready": sum(1 for r in ranked if r["state"] == "ready"), "blocked": sum(1 for r in ranked if r["state"] == "blocked"),
                        "readiness_not_known": sum(1 for r in ranked if r["state"] == "not_known")},
           "ranked": ranked, "last_known": last_known,
           "by_site": [{"site": s, "ready": c["ready"], "not_known": c["not_known"], "blocked": c["blocked"], "total": sum(c.values())} for s, c in sorted(by_site.items(), key=lambda kv: (-sum(kv[1].values()), kv[0]))],
           "by_blocker": [{"blocker": b, "devices": n} for b, n in blocker_count.most_common()]}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
