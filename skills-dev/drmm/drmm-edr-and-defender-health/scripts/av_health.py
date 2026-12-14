#!/usr/bin/env python3
"""Rank protection that is present but not healthy, for EDR and Defender Health. Counts, order and the verdict come from here.

Input (stdin or a path): JSON
  {"params":  {"now_ms": int, "stale_hours": 24, "matched": int|null (total the filters reported)},
   "sites":   {siteUid: site name}              (the _enhanced.siteNames maps, merged),
   "edr_uids":    [device_uid, ...]             (members of the "Datto EDR" filter; omit when not read),
   "server_uids": [device_uid, ...]             (members of "All Server O/S"; omit to use the OS name),
   "devices": [list_devices / get_device rows as returned]}
  device row: hostname, operatingSystem, online, lastSeen (ms), siteUid, device_uid, device_type,
              antivirus {product, status} or {} (no data). Flat av_product / av_status / last_seen_ms also accepted.
Status values seen live: RunningAndUpToDate, RunningAndNotUpToDate, NotRunning, NotDetected.
device_type is chassis text and is never used for server vs workstation; only to spot ESXi hosts.
First cut: Microsoft Defender and the Datto product (reported as "Datto AV" or "Datto EDR") get a run request.
Output: JSON {"verdict", "coverage", "ranked", "last_known", "by_family", "no_data", "coverage_gaps", "excluded"}
"""
import json
import sys
from collections import Counter

HEALTHY = "RunningAndUpToDate"
GAP = "NotDetected"
REASON = {"NotRunning": "Protection is not running",
          "RunningAndNotUpToDate": "Protection is running but not up to date"}
FIX_FAMILIES = ("Microsoft Defender", "Datto AV/EDR")


def family(product):
    p = (product or "").lower()
    if not p:
        return "Product not reported"
    if "datto" in p or "infocyte" in p:
        return "Datto AV/EDR"
    if "defender" in p or p.startswith("microsoft"):
        return "Microsoft Defender"
    return "Other (report only)"


def is_esxi(d):
    return "esxi" in (d.get("device_type") or "").lower() or "esxi" in (d.get("operatingSystem") or "").lower()


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params", {})
    now, stale_ms = p.get("now_ms"), p.get("stale_hours", 24) * 3600000
    sites = raw.get("sites", {})
    edr = set(raw["edr_uids"]) if "edr_uids" in raw else None
    servers = set(raw["server_uids"]) if "server_uids" in raw else None
    ranked, last_known, no_data, gaps, excluded = [], [], [], [], []
    fam_count = Counter()
    c = Counter()
    for d in raw.get("devices", []):
        uid = d.get("device_uid")
        site = sites.get(d.get("siteUid"), d.get("site") or d.get("siteUid"))
        seen = d.get("lastSeen", d.get("last_seen_ms"))
        if is_esxi(d):
            excluded.append({"hostname": d.get("hostname"), "site": site, "reason": "ESXi host: no antivirus record", "last_seen_ms": seen})
            continue
        c["read"] += 1
        online = bool(d.get("online"))
        c["online" if online else "offline"] += 1
        stale = bool(online and now and seen and now - seen > stale_ms)
        c["check_in_stale"] += stale
        av = d.get("antivirus")
        if isinstance(av, dict):
            product, status = av.get("product"), av.get("status")
        else:
            product, status = d.get("av_product"), d.get("av_status")
        if servers is not None:
            server = uid in servers
        else:
            server = "server" in (d.get("operatingSystem") or "").lower()
        row = {"hostname": d.get("hostname"), "device_uid": uid, "site": site,
               "type": "Server" if server else "Workstation", "os": d.get("operatingSystem"),
               "online": online, "last_seen_ms": seen, "check_in_stale": stale,
               "product": product if product else "not reported", "family": family(product), "status": status,
               "edr_filter": (uid in edr) if edr is not None else None}
        if not status:
            no_data.append(row)
            continue
        if status == HEALTHY:
            c["healthy"] += 1
            continue
        if status == GAP:
            gaps.append(row)
            continue
        row["reason"] = REASON.get(status, "Status %s not recognised; check it in the product's console" % status)
        row["tier"] = (1 if status == "NotRunning" else 2) if server else (3 if status == "NotRunning" else 4)
        row["next"] = "run_request" if row["family"] in FIX_FAMILIES and online else ("report_only" if online else "none_offline")
        if online:
            ranked.append(row)
            fam_count[row["family"]] += 1
        else:
            last_known.append(row)
    key = lambda r: (r["tier"], r["hostname"] or "")
    ranked.sort(key=key)
    last_known.sort(key=key)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    srv = lambda rows: sum(r["type"] == "Server" for r in rows)
    if not c["read"]:
        verdict = {"level": "none", "text": "No devices in scope (after excluding ESXi hosts). No verdict."}
    elif ranked:
        level = "red" if any(r["tier"] in (1, 3) for r in ranked) else "orange"
        verdict = {"level": level, "text": "%d servers and %d workstations online have protection that is not healthy" % (srv(ranked), len(ranked) - srv(ranked))}
    elif not c["online"]:
        verdict = {"level": "unknown", "text": "No device in scope is online; current state cannot be judged. %d last reported not healthy." % len(last_known)}
    elif last_known:
        verdict = {"level": "orange", "text": "No online device is unhealthy; %d offline devices last reported protection not healthy" % len(last_known)}
    else:
        verdict = {"level": "green", "text": "Every online device with antivirus data reports RunningAndUpToDate"}
    cov = {"matched": p.get("matched"), "read": c["read"], "esxi_excluded": len(excluded), "online": c["online"], "offline": c["offline"],
           "check_in_stale": c["check_in_stale"], "healthy": c["healthy"], "unhealthy_online": len(ranked),
           "unhealthy_offline": len(last_known), "no_av_data": len(no_data), "not_detected": len(gaps)}
    out = {"verdict": verdict, "coverage": cov, "ranked": ranked, "last_known": last_known,
           "by_family": [{"family": k, "devices": v} for k, v in sorted(fam_count.items(), key=lambda kv: (-kv[1], kv[0]))],
           "no_data": sorted(no_data, key=lambda r: r["hostname"] or ""), "coverage_gaps": sorted(gaps, key=lambda r: r["hostname"] or ""),
           "excluded": excluded}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
