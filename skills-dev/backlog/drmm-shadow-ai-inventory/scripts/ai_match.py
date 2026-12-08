#!/usr/bin/env python3
"""Match software names against the AI-tool catalogue for Shadow AI Inventory. Counting is done here.

Input (stdin or a path): JSON {"catalogue_path": "catalogue.json", "devices": [...]}
  device  hostname, site, device_type ("server"|"workstation"|other), online (bool),
          software [{"name", "version"}] or null when the list was not read
Catalogue entries: {"tool", "category", "match": [substrings]}; the file also carries "owner" and "updated".
Output: JSON {"coverage", "by_site", "by_tool", "devices", "review"}
"""
import json
import os
import sys
from collections import Counter, defaultdict


def main():
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    cpath = raw.get("catalogue_path") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalogue.json")
    cat = json.load(open(cpath))
    entries = cat["tools"]
    rows, unread, clean = [], 0, 0
    by_tool, by_site, versions = Counter(), defaultdict(set), defaultdict(Counter)
    for d in raw["devices"]:
        sw = d.get("software")
        if sw is None:
            unread += 1
            continue
        hits = {}
        for item in sw:
            n = (item.get("name") or "").lower()
            for e in entries:
                if any(m in n for m in e["match"]):
                    hits.setdefault(e["tool"], (e["category"], item.get("name"), item.get("version")))
        if not hits:
            clean += 1
            continue
        row = {"hostname": d["hostname"], "site": d.get("site"), "device_type": d.get("device_type"), "online": bool(d.get("online")),
               "tools": [{"tool": t, "category": c, "installed_as": nm, "version": v} for t, (c, nm, v) in hits.items()]}
        rows.append(row)
        for t, (c, nm, v) in hits.items():
            by_tool[t] += 1
            by_site[d.get("site") or "unknown"].add(d["hostname"])
            versions[t][v or "no version"] += 1
    review = [r["hostname"] for r in rows if r["device_type"] == "server"]
    rows.sort(key=lambda r: (0 if r["device_type"] == "server" else 1, -len(r["tools"]), r["hostname"]))
    out = {"coverage": {"devices": len(raw["devices"]), "software_read": len(raw["devices"]) - unread, "software_not_read": unread,
                        "devices_with_ai_tools": len(rows), "clean": clean, "catalogue_tools": len(entries),
                        "catalogue_owner": cat.get("owner"), "catalogue_updated": cat.get("updated")},
           "by_site": [{"site": s, "devices": len(h)} for s, h in sorted(by_site.items(), key=lambda kv: (-len(kv[1]), kv[0]))],
           "by_tool": [{"tool": t, "devices": n, "versions": dict(versions[t])} for t, n in sorted(by_tool.items(), key=lambda kv: (-kv[1], kv[0]))],
           "devices": rows, "review": review}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
