#!/usr/bin/env python3
"""Find competing RMM and remote-access tools in software lists for Rogue and Competing Tool Cleanup.
Counts and order come from here, not the model.

Input (stdin or a path): JSON {"params": {"expected_gone": [str], "extra_watch": [str]}, "devices": [...]}
  optional "catalogue_path"; default is catalogue.json beside this script (entries: tool, category, match, mode contains|start|word)
  device  hostname, site, device_type ("server"|"workstation"|other), online (bool),
          software [{"name": str, "version": str|null}]   (null software = list not read)
Output: JSON {"coverage", "ranked", "last_known", "by_tool", "by_site"}
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

NEVER_FLAG = ["datto rmm", "centrastage", "datto remote",  # the product under management is never a finding
              "kaseya", "vsa agent", "vsa x", "pulseway"]  # nor are other Kaseya products (VSA 9, VSA X, Pulseway)
REMOTE = ("remote_access", "tunnel", "customer_list")  # categories that rank as remote access, not as another RMM


def norm(s):
    return (s or "").lower()


def load_catalogue(path=None):
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalogue.json")
    cat = json.load(open(path))
    entries = []
    for e in cat["tools"]:
        pats = []
        for m in e["match"]:
            if e.get("mode") == "contains":
                pats.append(lambda n, m=m: m in n)
            else:
                rx = re.compile(r"(?<![a-z0-9])" + re.escape(m) + (r"(?![a-z])" if e.get("mode") == "word" else ""))
                pats.append(lambda n, rx=rx: rx.search(n) is not None)
        entries.append((e["tool"], e["category"], pats, e.get("note")))
    return cat, entries


def match(name, entries, extra):
    n = norm(name)
    if any(k in n for k in NEVER_FLAG):
        return None
    for label, cat, pats, note in entries:
        if any(p(n) for p in pats):
            return label, cat, note
    for e in extra:
        if norm(e) and norm(e) in n:
            return e, "customer_list", None
    return None


def main():
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params", {})
    gone = [norm(x) for x in p.get("expected_gone", [])]
    extra = p.get("extra_watch", [])
    catalogue, entries = load_catalogue(raw.get("catalogue_path"))
    ranked, last_known, clean, unread = [], [], 0, 0
    by_tool, by_site = Counter(), defaultdict(int)
    for d in raw["devices"]:
        sw = d.get("software")
        if sw is None:
            unread += 1
            continue
        found = {}
        for item in sw:
            m = match(item.get("name"), entries, extra)
            if m:
                found.setdefault(m[0], (m[1], item.get("name"), item.get("version"), m[2]))
        if not found:
            clean += 1
            continue
        tools = []
        for label, (cat, raw_name, ver, note) in found.items():
            expected = any(g and (g in norm(label) or g in norm(raw_name)) for g in gone)
            tools.append({"tool": label, "category": cat, "installed_as": raw_name, "version": ver,
                          "label": "expected leftover" if expected else "unexpected", **({"note": note} if note else {})})
        has_unexp_rmm = any(t["category"] == "other_rmm" and t["label"] == "unexpected" for t in tools)
        has_leftover = any(t["label"] == "expected leftover" for t in tools)
        server = d.get("device_type") == "server"
        if has_unexp_rmm:
            tier, why = 1, "Another RMM that was not expected"
        elif has_leftover:
            tier, why = 2, "Leftover from a migration the user named"
        elif server:
            tier, why = 3, "Remote-access tool on a server"
        else:
            tier, why = 4, "Remote-access tool"
        row = {"hostname": d["hostname"], "site": d.get("site"), "device_type": d.get("device_type"),
               "tier": tier, "why": why, "tools": tools}
        if d.get("online"):
            ranked.append(row)
            by_site[d.get("site") or "unknown"] += 1
            for t in tools:
                by_tool[(t["tool"], t["label"])] += 1
        else:
            last_known.append(row)
    key = lambda r: (r["tier"], 0 if r["device_type"] == "server" else 1, r["hostname"])
    ranked.sort(key=key)
    last_known.sort(key=key)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    out = {"coverage": {"devices": len(raw["devices"]), "software_read": len(raw["devices"]) - unread, "software_not_read": unread,
                        "devices_with_findings_online": len(ranked), "devices_with_findings_offline": len(last_known), "clean": clean,
                        "expected_gone": p.get("expected_gone", []), "extra_watch": extra,
                        "catalogue_products": len(entries), "catalogue_updated": catalogue.get("updated")},
           "ranked": ranked, "last_known": last_known,
           "by_tool": [{"tool": k[0], "label": k[1], "devices": v} for k, v in sorted(by_tool.items(), key=lambda kv: (-kv[1], kv[0]))],
           "by_site": [{"site": s, "devices": n} for s, n in sorted(by_site.items(), key=lambda kv: (-kv[1], kv[0]))]}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
