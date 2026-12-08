#!/usr/bin/env python3
"""Rank protection that is present but unhealthy, for EDR and Defender Health. Counts and order come from here.

Input (stdin or a path): JSON {"devices": [...], "alerts": [...]}
  device  hostname, site, device_type ("server"|"workstation"|other), online (bool),
          av_product (str|null), av_status (str|null: RunningAndUpToDate|RunningAndNotUpToDate|NotRunning|NotDetected; null = no data),
          edr_present (bool|null: from the account's EDR software filter)
  alert   hostname, text (monitor name and diagnostics text), timestamp_ms
First cut: Microsoft Defender and Datto EDR get a remediation. Every other product is reported only.
Output: JSON {"coverage", "ranked", "last_known", "by_family", "no_data"}
"""
import json
import sys
from collections import Counter

SIGNALS = [("tamper", "Tamper protection is off or changed"), ("definition", "Definitions are out of date"),
           ("defender update", "Defender updates are failing"), ("last scan", "Scan is overdue")]


def family(d):
    p = (d.get("av_product") or "").lower()
    if "datto edr" in p or "infocyte" in p or d.get("edr_present") and "datto" in p:
        return "Datto EDR"
    if "defender" in p or p.startswith("microsoft"):
        return "Microsoft Defender"
    return "Other (report only)" if p else None


def signals(host, alerts):
    found = []
    for a in alerts:
        if a.get("hostname") == host:
            t = (a.get("text") or "").lower()
            for key, label in SIGNALS:
                if key in t and label not in found:
                    found.append(label)
    return found


def main():
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    alerts = raw.get("alerts", [])
    ranked, last_known, no_data, healthy = [], [], [], 0
    fam_count = Counter()
    for d in raw["devices"]:
        status = d.get("av_status")
        fam = family(d)
        sig = signals(d["hostname"], alerts)
        if status is None and not sig:
            no_data.append(d["hostname"])
            continue
        reasons = list(sig)
        if status == "NotRunning":
            reasons.insert(0, "Protection is not running")
        elif status == "RunningAndNotUpToDate":
            reasons.insert(0, "Protection is running but not up to date")
        elif status == "NotDetected":
            reasons.insert(0, "No protection detected (coverage gap)")
        if not reasons:
            healthy += 1
            continue
        server = d.get("device_type") == "server"
        if status in ("NotRunning", "NotDetected"):
            tier = 1 if server else 3
        else:
            tier = 2 if server else 4
        fixable = fam in ("Microsoft Defender", "Datto EDR") and status != "NotDetected"
        row = {"hostname": d["hostname"], "site": d.get("site"), "device_type": d.get("device_type"), "product": d.get("av_product"),
               "family": fam, "status": status, "tier": tier, "reasons": reasons,
               "next": ("component" if fixable else ("coverage_gap" if status == "NotDetected" else "report_only"))}
        if d.get("online"):
            ranked.append(row)
            fam_count[fam or "No product reported"] += 1
        else:
            last_known.append(row)
    key = lambda r: (r["tier"], 0 if r["device_type"] == "server" else 1, r["hostname"])
    ranked.sort(key=key)
    last_known.sort(key=key)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    out = {"coverage": {"devices": len(raw["devices"]), "unhealthy_online": len(ranked), "unhealthy_offline": len(last_known),
                        "healthy": healthy, "no_av_data": len(no_data), "alerts_read": len(alerts)},
           "ranked": ranked, "last_known": last_known,
           "by_family": [{"family": k, "devices": v} for k, v in sorted(fam_count.items(), key=lambda kv: (-kv[1], kv[0]))],
           "no_data": sorted(no_data)}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
