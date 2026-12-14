#!/usr/bin/env python3
"""Match software names against the AI-tool catalogue for Shadow AI Inventory. Counting is done here.

Input (stdin or a path): JSON {"catalogue_path": optional, "params": {"now_ms": int}, "devices": [...]}
  device  hostname, site, device_uid, operating_system, online (bool), last_seen_ms,
          server (true|false|null: membership of filter 13 All Server O/S or 81 All Windows Servers; null when not checked),
          esxi (bool, optional: membership of filter 6 ESXi),
          software [{"name", "version"}] or null when the list was not read,
          software_complete (bool, default true; false when paging stopped before the last page)
  device_type is ignored: it is chassis text, not a server flag.
Catalogue entries: {"tool", "category", "match": [substrings], "match_exact": [whole names], "builtin": bool};
  the file also carries "owner" and "updated". Built-in entries are counted apart and never make a device "with AI tools".
  When several rows match one tool, the shortest name (the app, not its driver or add-in) gives the version.
Output: JSON {"coverage", "by_site", "by_tool", "builtin", "devices", "review"}
"""
import json
import os
import sys
from collections import Counter, defaultdict

DAY_MS = 86400000


def role(d):
    if d.get("esxi") or "esxi" in (d.get("operating_system") or "").lower():
        return "esxi"
    if d.get("server") is not None:
        return "server" if d["server"] else "workstation"
    os_name = (d.get("operating_system") or "").lower()
    if "server" in os_name:
        return "server"
    if "windows" in os_name or "mac" in os_name:
        return "workstation"
    return "unknown"


def matches(entry, name):
    n = name.lower().strip()
    return n in [m.lower() for m in entry.get("match_exact", [])] or any(m in n for m in entry.get("match", []))


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    cpath = raw.get("catalogue_path") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalogue.json")
    cat = json.load(open(cpath))
    entries = cat["tools"]
    now = (raw.get("params") or {}).get("now_ms")
    rows, cov = [], Counter()
    by_tool, by_site, versions = Counter(), defaultdict(set), defaultdict(Counter)
    builtin_tool, builtin_versions = Counter(), defaultdict(Counter)
    for d in raw["devices"]:
        r = role(d)
        if r == "esxi":
            cov["esxi_excluded"] += 1
            continue
        cov["devices"] += 1
        sw = d.get("software")
        if sw is None:
            cov["software_not_read"] += 1
            continue
        cov["software_read"] += 1
        partial = d.get("software_complete") is False
        cov["software_partial"] += partial
        cov["software_empty"] += not sw
        hits, bhits = {}, {}
        for item in sw:
            nm = item.get("name") or ""
            for e in entries:
                if matches(e, nm):
                    # Several rows can match one tool ("Krisp" and "Krisp Audio Drivers"): keep the shortest name, the app itself.
                    tgt = bhits if e.get("builtin") else hits
                    if e["tool"] not in tgt or len(nm) < len(tgt[e["tool"]][1]):
                        tgt[e["tool"]] = (e["category"], nm, item.get("version") or None)
        for t, (_, _, v) in bhits.items():
            builtin_tool[t] += 1
            builtin_versions[t][v or "no version"] += 1
        if not hits:
            cov["clean" if not partial else "partial_no_match"] += 1
            continue
        last = d.get("last_seen_ms")
        online = bool(d.get("online"))
        row = {"hostname": d["hostname"], "site": d.get("site"), "device_uid": d.get("device_uid"), "role": r,
               "online": online, "last_seen_ms": last,
               "last_seen_age_hours": round((now - last) / 3600000.0, 1) if now and last else None,
               "check_in_stale": bool(online and now and last and now - last > DAY_MS),
               "state": "online" if online else "offline (last reported)", "software_partial": partial,
               "tools": [{"tool": t, "category": c, "installed_as": nm, "version": v} for t, (c, nm, v) in sorted(hits.items())]}
        rows.append(row)
        by_site[d.get("site") or "unknown"].add(d["hostname"])
        for t, (_, _, v) in hits.items():
            by_tool[t] += 1
            versions[t][v or "no version"] += 1
    rows.sort(key=lambda r: (0 if r["role"] == "server" else 1, 0 if r["online"] else 1, -len(r["tools"]), r["hostname"]))
    cats = {e["tool"]: e["category"] for e in entries}
    out = {"coverage": {"devices": cov["devices"], "software_read": cov["software_read"], "software_not_read": cov["software_not_read"],
                        "software_partial": cov["software_partial"], "software_empty": cov["software_empty"],
                        "esxi_excluded": cov["esxi_excluded"], "devices_with_ai_tools": len(rows),
                        "devices_with_ai_tools_online": sum(r["online"] for r in rows),
                        "devices_with_ai_tools_offline": sum(not r["online"] for r in rows),
                        "servers_with_ai_tools": sum(r["role"] == "server" for r in rows),
                        "unknown_role_with_ai_tools": sum(r["role"] == "unknown" for r in rows),
                        "clean": cov["clean"], "partial_no_match": cov["partial_no_match"],
                        "catalogue_tools": sum(not e.get("builtin") for e in entries),
                        "catalogue_owner": cat.get("owner"), "catalogue_updated": cat.get("updated")},
           "by_site": [{"site": s, "devices": len(h)} for s, h in sorted(by_site.items(), key=lambda kv: (-len(kv[1]), kv[0]))],
           "by_tool": [{"tool": t, "category": cats[t], "devices": n, "versions": dict(versions[t])}
                       for t, n in sorted(by_tool.items(), key=lambda kv: (-kv[1], kv[0]))],
           "builtin": [{"tool": t, "devices": n, "versions": dict(builtin_versions[t])} for t, n in sorted(builtin_tool.items())],
           "devices": rows,
           "review": [{"hostname": r["hostname"], "site": r["site"], "tools": [x["tool"] for x in r["tools"]]} for r in rows if r["role"] == "server"]}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
