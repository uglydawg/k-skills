#!/usr/bin/env python3
"""Decide which open alerts have proof that the condition is over, for Close-out Sweep. Rules and counts are here.

Input (stdin or a path): JSON {"params": {"batch_cap": 20, "read_at": "text"}, "items": [...]}
  item  alert_uid, hostname, site, monitor_type ("offline"|"patch"|"disk"|"cpu"|"memory"|"service"|other),
        device_online (bool|null), metric_recovered (bool|null), patch_installed (bool|null),
        ticket_id (str|null), ticket_open (bool|null)
Condition over: offline alerts need the device online now; patch alerts need the patch installed; every other
type needs the metric recovered. Anything else is "keep" with the reason. The script proposes; a person approves.
Output: JSON {"coverage", "batch", "next_batches", "keep", "groups"}
"""
import json
import sys
from collections import Counter, defaultdict


def proof(i, read_at):
    t = i.get("monitor_type")
    if t == "offline" and i.get("device_online") is True:
        return "%s is online as of %s" % (i["hostname"], read_at)
    if t == "patch" and i.get("patch_installed") is True:
        return "The patch is installed on %s as of %s" % (i["hostname"], read_at)
    if t not in ("offline", "patch") and i.get("metric_recovered") is True:
        return "The %s reading on %s has recovered as of %s" % (t, i["hostname"], read_at)
    return None


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {"batch_cap": 20, "read_at": "this read", **raw.get("params", {})}
    can, keep = [], []
    for i in raw["items"]:
        pr = proof(i, p["read_at"])
        if not pr:
            reason = "No proof the condition is over"
            if i.get("monitor_type") == "offline" and i.get("device_online") is None:
                reason = "Device state not read"
            keep.append({"alert_uid": i["alert_uid"], "hostname": i["hostname"], "site": i.get("site"), "monitor_type": i.get("monitor_type"), "reason": reason})
            continue
        acts = ["resolve_alert"]
        if i.get("ticket_id") and i.get("ticket_open") is not False:
            acts.append("add_ticket_note")
        can.append({"alert_uid": i["alert_uid"], "hostname": i["hostname"], "site": i.get("site"), "monitor_type": i.get("monitor_type"),
                    "ticket_id": i.get("ticket_id"), "proof": pr, "actions": acts})
    can.sort(key=lambda r: (r["site"] or "", r["monitor_type"] or "", r["hostname"]))
    groups = defaultdict(list)
    for r in can:
        groups[(r["monitor_type"], r["site"])].append(r["hostname"])
    cap = int(p["batch_cap"])
    out = {"coverage": {"alerts_read": len(raw["items"]), "can_close": len(can), "keep": len(keep), "batch_cap": cap,
                        "with_ticket_note": sum(1 for r in can if "add_ticket_note" in r["actions"]),
                        "keep_reasons": dict(Counter(k["reason"] for k in keep))},
           "batch": can[:cap], "next_batches": max(0, (len(can) - cap + cap - 1) // cap) if len(can) > cap else 0,
           "keep": keep,
           "groups": [{"monitor_type": k[0], "site": k[1], "devices": sorted(set(v)), "alerts": len(v)} for k, v in sorted(groups.items(), key=lambda kv: (-len(kv[1]), str(kv[0])))]}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
