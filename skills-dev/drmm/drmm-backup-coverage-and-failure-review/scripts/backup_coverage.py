#!/usr/bin/env python3
"""Backup Coverage and Failure Review: which devices have no backup agent, and which have open backup alerts?

Input (stdin or a path): JSON
  params   {agents: {"match text": "product"}, ignore: [str]}  agents replaces the default list; matched case-insensitive, contains
  scope    text, echoed
  devices  list_devices rows: hostname, device_uid, siteUid, operatingSystem, online, lastSeen; plus
           software  [{"name", "version"}] from list_device_software; null = not read
           software_complete  false when paging stopped before the last page (default true)
           site  site name (optional)
  alerts   list_alerts rows (open and/or resolved); only monitor_type containing "backup" is used,
           and only alerts on the devices given (alerts may be read account-wide for a filter scope)
Output: JSON {coverage, uncovered, not_confirmed, two_products, by_product, alerts, not_endpoints, verdict}

Server or workstation from the OS name ("server"), never device_type. No OS = appliance or network device, set apart.
"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone

# Proposed defaults. Names seen live on the test tenant are marked *; the rest are not verified.
AGENTS = {
    "datto windows agent": "Datto SIRIS/ALTO agent",  # *
    "datto backup agent": "Datto Backup Agent",  # *
    "datto endpoint backup": "Datto Endpoint Backup",  # *
    "datto file protection": "Datto File Protection",  # *
    "datto cloud continuity": "Datto Cloud Continuity",  # *
    "unitrends agent": "Unitrends",  # *
    "shadowprotect": "ShadowProtect",
    "veeam agent": "Veeam", "veeam backup": "Veeam",
    "acronis": "Acronis",
    "backup manager": "Cove / N-able Backup Manager",
    "axcient": "Axcient", "replibit": "Axcient",
    "carbonite": "Carbonite",
    "dattobd": "Datto Linux Agent",
}


def iso(ms):
    return None if ms is None else datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {"agents": AGENTS, "ignore": [], **raw.get("params", {})}
    agents = {k.lower(): v for k, v in p["agents"].items()}
    ignore = [t.lower() for t in p["ignore"]]
    uncovered, not_confirmed, two, not_endpoints, by_product, not_read = [], [], [], [], Counter(), []
    covered = 0
    for d in raw.get("devices") or []:
        os_name = d.get("operatingSystem")
        base = {"hostname": d.get("hostname"), "device_uid": d.get("device_uid"), "site": d.get("site") or d.get("siteUid"),
                "os": os_name, "online": d.get("online"), "last_seen": iso(d.get("lastSeen"))}
        if not os_name:
            not_endpoints.append(base)
            continue
        base["class"] = "server" if "server" in os_name.lower() else "workstation"
        sw = d.get("software")
        if sw is None:
            not_read.append(base)
            continue
        names = [s.get("name") or "" for s in sw if not any(t in (s.get("name") or "").lower() for t in ignore)]
        found = sorted({prod for n in names for m, prod in agents.items() if m in n.lower()})
        if found:
            covered += 1
            by_product.update(found)
            if len(found) > 1:
                two.append({**base, "products": found})
        elif d.get("software_complete", True):
            uncovered.append(base)
        else:
            not_confirmed.append(base)
    rank = lambda r: (r["class"] != "server", not r["online"], r["hostname"] or "")
    for rows in (uncovered, not_confirmed, two):
        rows.sort(key=rank)
    alerts, seen = [], set()
    in_scope = {d.get("device_uid") for d in raw.get("devices") or []}
    for a in raw.get("alerts") or []:
        src = a.get("source") or {}
        if "backup" not in (a.get("monitor_type") or "") or a.get("alertUid") in seen:
            continue
        if in_scope and src.get("device_uid") not in in_scope:
            continue
        seen.add(a.get("alertUid"))
        alerts.append({"alert_uid": a.get("alertUid"), "status": "resolved" if a.get("resolved") else "open", "priority": a.get("priority"),
                       "raised": iso(a.get("timestamp")), "hostname": src.get("device_name"), "site": src.get("site_name"),
                       "ticket": a.get("ticketNumber")})
    alerts.sort(key=lambda r: (r["status"] != "open", r["raised"] or ""))
    open_n = sum(r["status"] == "open" for r in alerts)
    servers_un = sum(r["class"] == "server" for r in uncovered)
    endpoints = covered + len(uncovered) + len(not_confirmed)
    if not endpoints and not alerts:
        verdict = {"code": "nothing_read", "text": "No software lists or backup alerts read."}
    elif uncovered or open_n:
        bits = []
        if uncovered:
            bits.append("%d device(s) with no backup agent found, %d of them servers" % (len(uncovered), servers_un))
        if open_n:
            bits.append("%d open backup alert(s)" % open_n)
        verdict = {"code": "flagged", "text": "; ".join(bits) + "."}
    else:
        verdict = {"code": "clear", "text": "%d of %d devices read have a backup agent; no open backup alerts." % (covered, endpoints)}
    out = {
        "coverage": {"devices": len(raw.get("devices") or []), "endpoints_read": endpoints, "covered": covered,
                     "software_not_read": len(not_read), "not_endpoints": len(not_endpoints),
                     "backup_alerts": len(alerts), "scope": raw.get("scope"),
                     "agents": "default" if p["agents"] is AGENTS else sorted(agents), "ignore": p["ignore"]},
        "uncovered": uncovered, "not_confirmed": not_confirmed, "software_not_read": not_read, "two_products": two,
        "by_product": dict(by_product.most_common()), "alerts": alerts, "not_endpoints": not_endpoints, "verdict": verdict,
    }
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
