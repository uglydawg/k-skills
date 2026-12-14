#!/usr/bin/env python3
"""Find competing RMM and remote-access tools in software lists for Rogue and Competing Tool Cleanup.
Counts, order and the uninstaller lookup come from here, not the model.

Input (stdin or a path): JSON
  {"params": {"expected_gone": [str], "extra_watch": [str], "now_ms": int (default: now),
              "devices_in_scope": int (devices the scope matched; default: len(devices))},
   "devices": [...], "components": [...] (optional), "components_complete": bool (default true)}
  optional "catalogue_path"; default is catalogue.json beside this script (entries: tool, category, match, mode contains|start|word)
  device  the list_devices fields as returned: hostname, device_uid, siteUid, site (name), operatingSystem, online,
          lastSeen (ms), device_type (chassis text, ignored for class); plus
          server  true|false from filter membership (All Server O/S / All Desktop O/S), or omitted
          software  [{"name": str, "version": str}] from list_device_software, all pages; null = list not read
          software_complete  false when paging stopped before the last page (default true)
  component  list_components rows: name, component_uid, variables
Output: JSON {"coverage", "verdict", "ranked", "check_first", "last_known", "not_endpoints", "by_tool", "by_site",
              "generic_uninstallers"}
"""
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict

# Datto and other Kaseya products are never a finding, whatever the catalogue says.
NEVER_FLAG = ["datto", "centrastage", "aem agent", "rocketagent", "rocketcyber", "infocyte",
              "kaseya", "vsa agent", "vsa x", "pulseway", "unitrends", "it glue", "itglue", "autotask",
              "spanning backup", "graphus", "bullphish", "rapidfire", "network detective"]
STALE_MS = 24 * 3600 * 1000
UNINSTALL_WORDS = ("uninstall", "remover", "removal")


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


def never_flag(name):
    n = norm(name)
    return any(k in n for k in NEVER_FLAG)


def match(name, entries, extra):
    n = norm(name)
    if never_flag(n):
        return None
    for label, cat, pats, note in entries:
        if any(p(n) for p in pats):
            return label, cat, note
    for e in extra:
        if norm(e) and norm(e) in n:
            return e, "customer_list", None
    return None


def device_class(d):
    """server | workstation | unknown. From filter membership, else the OS name. Never from device_type."""
    if d.get("server") is True:
        return "server", "filter"
    if d.get("server") is False:
        return "workstation", "filter"
    os_name = norm(d.get("operatingSystem"))
    if "server" in os_name:
        return "server", "os"
    if "windows" in os_name or "mac" in os_name or "os x" in os_name:
        return "workstation", "os"
    return "unknown", "none"


def not_endpoint(d):
    """Reason the record has no software list to read, or None. ESXi hosts and OS-less records (network, backup appliances)."""
    os_name = norm(d.get("operatingSystem"))
    uid, site = d.get("device_uid") or "", d.get("siteUid") or ""
    if "esxi" in os_name or (site and uid.startswith(site + "-")):
        return "ESXi host or network device record"
    if not os_name and d.get("software") is None:
        return "no operating system in the record"
    return None


def map_uninstallers(components, entries, extra):
    """tool label -> [{name, component_uid}] for components whose name says uninstall and names the tool."""
    out, generic = defaultdict(list), []
    for c in components or []:
        n = norm(c.get("name"))
        if not any(w in n for w in UNINSTALL_WORDS) or never_flag(n):
            continue
        hit = match(n, entries, extra)
        ref = {"name": c.get("name"), "component_uid": c.get("component_uid")}
        if hit:
            out[hit[0]].append(ref)
        elif "software" in n or "msi" in n:
            generic.append(ref)
    return out, generic


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params", {})
    now = p.get("now_ms") or int(time.time() * 1000)
    gone = [norm(x) for x in p.get("expected_gone", [])]
    extra = p.get("extra_watch", [])
    catalogue, entries = load_catalogue(raw.get("catalogue_path"))
    uninst, generic = map_uninstallers(raw.get("components"), entries, extra)
    have_components = raw.get("components") is not None
    ranked, check_first, last_known, skipped = [], [], [], []
    clean = unread = partial = stale = 0
    online_read = offline_read = 0
    by_tool, by_site = Counter(), defaultdict(int)
    for d in raw["devices"]:
        why_skip = not_endpoint(d)
        if why_skip:
            skipped.append({"hostname": d.get("hostname"), "device_uid": d.get("device_uid"), "why": why_skip})
            continue
        sw = d.get("software")
        if sw is None:
            unread += 1
            continue
        complete = d.get("software_complete", True) is not False
        partial += 0 if complete else 1
        online = bool(d.get("online"))
        online_read += online
        offline_read += not online
        last_seen = d.get("lastSeen")
        is_stale = bool(online and last_seen and now - last_seen > STALE_MS)
        stale += is_stale
        found = {}
        for item in sw:
            m = match(item.get("name"), entries, extra)
            if m:
                found.setdefault(m[0], (m[1], item.get("name"), item.get("version"), m[2]))
        if not found:
            clean += complete
            continue
        cls, cls_src = device_class(d)
        tools, notes_only = [], True
        for label, (cat, raw_name, ver, note) in found.items():
            named = any(g and (g in norm(label) or g in norm(raw_name)) for g in gone)
            watched = cat == "customer_list"
            if named:
                lab = "expected leftover"
            elif note and not watched:
                lab = "check first"
            else:
                lab = "unexpected"
            notes_only &= lab == "check first"
            t = {"tool": label, "category": cat, "installed_as": raw_name, "version": ver, "label": lab}
            if note:
                t["note"] = note
            t["uninstaller"] = uninst.get(label, []) if have_components else None
            tools.append(t)
        has_unexp_rmm = any(t["category"] == "other_rmm" and t["label"] == "unexpected" for t in tools)
        has_leftover = any(t["label"] == "expected leftover" for t in tools)
        if has_unexp_rmm:
            tier, why = 1, "Another RMM that was not expected"
        elif has_leftover:
            tier, why = 2, "Leftover from a migration the user named"
        elif notes_only:
            tier, why = 5, "May be deployed by Datto RMM itself: check the job history first"
        elif cls == "server":
            tier, why = 3, "Remote-access tool on a server"
        else:
            tier, why = 4, "Remote-access tool"
        row = {"hostname": d.get("hostname"), "device_uid": d.get("device_uid"), "site": d.get("site"),
               "operating_system": d.get("operatingSystem"), "device_class": cls, "class_from": cls_src,
               "online": online, "last_seen_ms": last_seen, "checkin_stale": is_stale,
               "software_complete": complete, "tier": tier, "why": why, "tools": tools}
        if not online:
            last_known.append(row)
            continue
        (check_first if tier == 5 else ranked).append(row)
        if tier != 5:
            by_site[d.get("site") or "unknown"] += 1
            for t in tools:
                if t["label"] != "check first":
                    by_tool[(t["tool"], t["label"])] += 1
    key = lambda r: (r["tier"], 0 if r["device_class"] == "server" else 1, norm(r["hostname"]))
    for lst in (ranked, check_first, last_known):
        lst.sort(key=key)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    read = online_read + offline_read
    rmm = sum(1 for r in ranked if r["tier"] == 1)
    leftover = sum(1 for r in ranked if r["tier"] == 2)
    remote = sum(1 for r in ranked if r["tier"] in (3, 4))
    if read == 0:
        verdict = {"colour": None, "kind": "nothing_read",
                   "text": "No software list could be read in this scope, so there is no verdict."}
    elif online_read == 0:
        verdict = {"colour": None, "kind": "no_online_devices",
                   "text": "No online device was read; %d offline device list(s) are last-known only. No verdict colour." % offline_read}
    elif rmm:
        verdict = {"colour": "red", "kind": "findings", "text": None}
    elif leftover or remote:
        verdict = {"colour": "orange", "kind": "findings", "text": None}
    elif check_first:
        verdict = {"colour": "orange", "kind": "check_first",
                   "text": "Only tools Datto RMM may deploy itself were found; not clean until the job history is checked."}
    else:
        verdict = {"colour": "green", "kind": "clean", "text": None}
    verdict.update({"devices_other_rmm": rmm, "devices_expected_leftover": leftover, "devices_remote_tool": remote,
                    "devices_check_first": len(check_first), "devices_offline_with_findings": len(last_known)})
    in_scope = p.get("devices_in_scope", len(raw["devices"]))
    out = {"coverage": {"devices_in_scope": in_scope, "devices_given": len(raw["devices"]),
                        "not_endpoints": len(skipped), "software_read": read, "software_read_online": online_read,
                        "software_read_offline": offline_read, "software_not_read": unread,
                        "software_partial": partial, "checkin_stale_online": stale, "clean": clean,
                        "devices_with_findings_online": len(ranked), "devices_check_first": len(check_first),
                        "devices_with_findings_offline": len(last_known),
                        "expected_gone": p.get("expected_gone", []), "extra_watch": extra,
                        "catalogue_products": len(entries), "catalogue_updated": catalogue.get("updated"),
                        "components_read": len(raw.get("components") or []) if have_components else None,
                        "components_complete": raw.get("components_complete", True) if have_components else None,
                        "now_ms": now},
           "verdict": verdict, "ranked": ranked, "check_first": check_first, "last_known": last_known,
           "not_endpoints": skipped,
           "by_tool": [{"tool": k[0], "label": k[1], "devices": v} for k, v in sorted(by_tool.items(), key=lambda kv: (-kv[1], kv[0]))],
           "by_site": [{"site": s, "devices": n} for s, n in sorted(by_site.items(), key=lambda kv: (-kv[1], kv[0]))],
           "generic_uninstallers": generic if have_components else None}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
