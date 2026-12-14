#!/usr/bin/env python3
"""Find configuration problems for Configuration Hygiene. Matching and counting are done here.

Input (stdin or a path): JSON {"params": {...}, "configs": [...], "rmm": [...]}
  params  require_identifier_types (list of config type names that must carry a serial or a MAC; default computers and servers),
          bad_statuses (list; default ["archived", "unknown", "inactive", "retired"])
  config  org, id, name, type, status, serial (str|null), macs [str], location (str|null), contact (str|null)
  rmm     hostname, site, online (bool), serial (str|null), macs [str]
Output: JSON {"coverage", "issues", "by_org", "by_issue"}
"""
import json
import re
import sys
from collections import Counter, defaultdict

DEFAULT_TYPES = ["laptop", "desktop", "workstation", "server", "computer", "virtual machine"]


def mac(m):
    return re.sub(r"[^0-9a-f]", "", (m or "").lower())


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params", {})
    req = [t.lower() for t in p.get("require_identifier_types", DEFAULT_TYPES)]
    bad = [s.lower() for s in p.get("bad_statuses", ["archived", "unknown", "inactive", "retired"])]
    cfgs = raw["configs"]
    rmm_by_mac, rmm_by_serial = {}, {}
    for r in raw.get("rmm", []):
        for m in r.get("macs") or []:
            rmm_by_mac[mac(m)] = r
        if r.get("serial"):
            rmm_by_serial[r["serial"].strip().lower()] = r
    seen = defaultdict(list)
    for c in cfgs:
        if c.get("serial"):
            seen[("serial", c["org"], c["serial"].strip().lower())].append(c)
        for m in c.get("macs") or []:
            if mac(m):
                seen[("mac", c["org"], mac(m))].append(c)
    issues = []

    def add(c, kind, detail):
        issues.append({"org": c["org"], "config": c["name"], "id": c.get("id"), "type": c.get("type"), "issue": kind, "detail": detail})

    for c in cfgs:
        t = (c.get("type") or "").lower()
        has_id = bool(c.get("serial")) or any(mac(m) for m in c.get("macs") or [])
        if t in req and not has_id:
            add(c, "missing_identifier", "No serial and no MAC")
        for (kind, org, val), group in seen.items():
            if org == c["org"] and len(group) > 1 and c in group and group[0] is c:
                add(c, "duplicate", "%s shared with %d other configuration(s)" % (kind, len(group) - 1))
        if (c.get("status") or "").lower() in bad:
            match = None
            for m in c.get("macs") or []:
                match = match or rmm_by_mac.get(mac(m))
            match = match or (rmm_by_serial.get(c["serial"].strip().lower()) if c.get("serial") else None)
            if match and match.get("online"):
                add(c, "inactive_but_online", "Status '%s' but the matching Datto RMM device is online" % c.get("status"))
        if not c.get("location"):
            add(c, "no_location", "No location")
        if not c.get("contact"):
            add(c, "no_contact", "No contact")
    by_issue = Counter(i["issue"] for i in issues)
    by_org = Counter(i["org"] for i in issues)
    order = {"inactive_but_online": 0, "duplicate": 1, "missing_identifier": 2, "no_location": 3, "no_contact": 4}
    issues.sort(key=lambda i: (order.get(i["issue"], 9), i["org"], i["config"]))
    out = {"coverage": {"configurations": len(cfgs), "rmm_devices_for_matching": len(raw.get("rmm", [])), "issues": len(issues),
                        "required_types": req, "bad_statuses": bad},
           "issues": issues, "by_issue": [{"issue": k, "count": v} for k, v in sorted(by_issue.items(), key=lambda kv: (order.get(kv[0], 9)))],
           "by_org": [{"org": o, "issues": n} for o, n in sorted(by_org.items(), key=lambda kv: (-kv[1], kv[0]))]}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
