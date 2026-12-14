#!/usr/bin/env python3
"""Rank agent health findings for Agent Coverage and Health. Counts, order and verdict come from here.

Input (stdin or a path): JSON {"params": {...}, "devices": [...]}
  params  offline_days (30), stale_hours (24), now_ms (default: now), devices_matched (devices in scope,
          default: len(devices))
  device  the list_devices / get_device fields as returned: hostname, operatingSystem, online, lastSeen (ms),
          device_uid, siteUid, device_type; plus site (name, from _enhanced.siteNames) and:
          agent_version  the version of the "Datto RMM" row in list_device_software, or null
          software_read  true when list_device_software was read to the last page for this device
Server or workstation comes from operatingSystem ("Server" in the name), never from device_type.
An online device whose lastSeen is older than stale_hours is "check-in stale": a finding on its own, never
"offline" and never tier 1 by itself (lastSeen can lag days on a device that is alive).
A device with no operatingSystem, or whose device_uid is "<siteUid>-<hostname>" (ESXi host), has no
Datto RMM agent to judge: it is listed under "agentless" and left out of everything else.
The latest release is NOT in the data. "Newest seen" is the highest version found in this scope.
Output: JSON {"coverage", "verdict", "versions", "ranked", "last_known", "long_offline", "agentless"}
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone

DAY = 86400000


def vkey(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "")) or None


def kind(d):
    os_name = d.get("operatingSystem")
    uid, site = d.get("device_uid") or "", d.get("siteUid") or ""
    if not os_name:
        return "agentless", "no operating system reported (network or other agentless device)"
    if (site and uid.startswith(site + "-")) or "esxi" in os_name.lower():
        return "agentless", "ESXi host (monitored without a Datto RMM agent)"
    return ("server" if "server" in os_name.lower() else "workstation"), None


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params", {})
    now = p.get("now_ms") or int(datetime.now(tz=timezone.utc).timestamp() * 1000)
    limit, stale_h = p.get("offline_days", 30), p.get("stale_hours", 24)
    devs = raw.get("devices", [])

    rows, agentless = [], []
    for d in devs:
        k, why = kind(d)
        ls = d.get("lastSeen")
        base = {"hostname": d.get("hostname"), "device_uid": d.get("device_uid"), "site": d.get("site"),
                "class": k, "operating_system": d.get("operatingSystem"), "online": bool(d.get("online")),
                "last_seen_ms": ls, "last_seen_age_days": round((now - ls) / DAY, 1) if ls else None}
        if k == "agentless":
            agentless.append(dict(base, why=why))
            continue
        base.update(agent_version=d.get("agent_version") if vkey(d.get("agent_version")) else None,
                    software_read=bool(d.get("software_read")))
        rows.append(base)

    seen = sorted({vkey(r["agent_version"]) for r in rows if r["agent_version"]}, reverse=True)
    dist = Counter(r["agent_version"] for r in rows if r["agent_version"])
    ranked, last_known, long_off = [], [], []
    for r in rows:
        if not r["online"]:
            age = r["last_seen_age_days"]
            (long_off if age is not None and age > limit else last_known).append(r)
            continue
        server, reasons, major = r["class"] == "server", [], False
        if r["agent_version"]:
            behind = seen.index(vkey(r["agent_version"]))
            r["versions_behind"] = behind
            if behind:
                reasons.append("Agent %s is %d version(s) behind the newest seen in this scope" % (r["agent_version"], behind))
                major = major or behind >= 2
        elif r["software_read"]:
            reasons.append("No \"Datto RMM\" row in the software list")
            major = True
        age = r["last_seen_age_days"]
        r["check_in_stale"] = r["last_seen_ms"] is None or (now - r["last_seen_ms"]) > stale_h * 3600000
        if r["check_in_stale"]:
            reasons.append("Online, but last check-in %s" % ("not reported" if age is None else "%.1f days ago" % age))
        if not reasons:
            continue
        r["reasons"] = reasons
        r["tier"] = (1 if major else 2) if server else (3 if major else 4)
        ranked.append(r)
    ranked.sort(key=lambda r: (r["tier"], -r.get("versions_behind", 0), -(r["last_seen_age_days"] or 0), r["hostname"] or ""))
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    last_known.sort(key=lambda r: (r["class"] != "server", r["last_seen_age_days"] or 0))
    long_off.sort(key=lambda r: (r["class"] != "server", -(r["last_seen_age_days"] or 0)))

    online = [r for r in rows if r["online"]]
    not_read = sum(1 for r in online if not r["software_read"])
    matched = p.get("devices_matched", len(devs))
    if not devs:
        verdict = {"colour": None, "headline": "The scope appears empty: no devices were read."}
    elif not online:
        verdict = {"colour": None, "headline": "No online device with an agent: %d offline (%d past %d days). Nothing to judge until one comes back." % (len(last_known) + len(long_off), len(long_off), limit)}
    elif any(r["tier"] == 1 for r in ranked):
        verdict = {"colour": "red", "headline": "%d online device(s) need a look, %d of them servers in tier 1." % (len(ranked), sum(1 for r in ranked if r["tier"] == 1))}
    elif ranked or long_off or not_read or matched > len(devs):
        bits = [(len(ranked), "online device(s) need a look"), (len(long_off), "long offline"),
                (not_read, "online device(s) with the version not read"), (matched - len(devs), "matched device(s) not read")]
        verdict = {"colour": "amber", "headline": "; ".join("%d %s" % b for b in bits if b[0] > 0) + "."}
    else:
        verdict = {"colour": "green", "headline": "Every online agent is on the newest version seen and checked in within %d hours." % stale_h}

    out = {"coverage": {"devices_matched": matched, "devices_read": len(devs), "agent_devices": len(rows),
                        "agentless": len(agentless), "online": len(online), "offline": len(rows) - len(online),
                        "software_read": sum(1 for r in rows if r["software_read"]),
                        "online_version_not_read": not_read,
                        "version_found": sum(1 for r in rows if r["agent_version"]),
                        "newest_version_seen": dict((vkey(v), v) for v in dist).get(seen[0]) if seen else None,
                        "versions_seen": len(seen), "needs_a_look": len(ranked),
                        "check_in_stale": sum(1 for r in online if r.get("check_in_stale")),
                        "offline_days_limit": limit, "stale_hours": stale_h,
                        "as_of": datetime.fromtimestamp(now / 1000, tz=timezone.utc).strftime("%d %b %Y %H:%M UTC")},
           "verdict": verdict,
           "versions": [{"version": v, "devices": n} for v, n in sorted(dist.items(), key=lambda kv: vkey(kv[0]), reverse=True)],
           "ranked": ranked, "last_known": last_known, "long_offline": long_off, "agentless": agentless}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
