#!/usr/bin/env python3
"""Classify Windows 10 devices for the Windows 10 Exit Planner. Counts and order come from here.

Input (stdin or a path): JSON {"params": {...}, "matched": int|null, "windows_11": int|null, "devices": [...]}
  params    now_ms (int, required for check-in ages), stale_hours (default 24)
  matched   devices the scope matched (for example the "MS Win 10" filter total); read vs matched goes in coverage
  windows_11  devices in the "MS Win 11" filter, context only
  device    device_uid, hostname, site, site_uid, online (bool), device_type (passed through, never used),
            os or operatingSystem, last_seen_ms or lastSeen (ms),
            audit: the get_device_audit "data" object, or null when not read
              (systemInfo.totalPhysicalMemory / totalCpuCores, physicalMemory[].size, logicalDisks[] C:, processors[].name,
               systemInfo.manufacturer / model)
            ram_bytes, cores, system_disk_bytes, cpu_name: optional flat values, used only when there is no audit
            readiness ("ready"|"blocked"|null: only from a readiness result the user supplied), readiness_reason
Windows 11 minimums checked from the audit: 4 GB memory, 2 cores, 64 GB system disk. TPM, Secure Boot and the
processor support list are NOT in the record. The processor NAME gives a hint (likely supported, likely not, unknown);
the hint never makes a device ready or blocked. Windows Server is out of scope.
cpu_* counts in coverage are over audited devices only.
Output: JSON {"coverage", "verdict", "ranked", "last_known", "by_site", "by_blocker"}
"""
import json
import re
import sys
from collections import Counter, defaultdict

GB = 1024 ** 3
SLACK = 0.9  # the audit reports usable memory/disk, a little under the nominal size
VM_WORDS = ("vmware", "virtual", "kvm", "qemu", "xen", "parallels", "virtualbox", "amazon ec2", "google compute")
NO_RECORD = "TPM, Secure Boot and CPU support are not in the device record"


def is_win10(os_name):
    o = (os_name or "").lower()
    return "windows 10" in o and "server" not in o


def cpu_hint(name):
    """Conservative hint from the processor name only. Returns (hint, reason)."""
    if not name:
        return "unknown", "no processor name in the audit"
    n = name.lower()
    if "core(tm)2" in n or "core2" in n or "core(tm) 2 " in n:
        return "likely_unsupported", "Intel Core 2 processor"
    if re.search(r"core\(tm\) ultra|core ultra", n):
        return "likely_supported", "Intel Core Ultra processor"
    m = re.search(r"\bi[3579]-(\d{3,5})", n)
    if m:
        d = m.group(1)
        gen = int(d[:2]) if len(d) == 5 or (len(d) == 4 and d[0] == "1") else (int(d[0]) if len(d) == 4 else 1)
        if gen >= 8:
            return "likely_supported", "Intel Core %dth generation (8th or later)" % gen
        if gen == 7:
            return "unknown", "Intel Core 7th generation: only a few models are supported"
        return "likely_unsupported", "Intel Core generation %d (before 8th)" % gen
    if "ryzen ai" in n:
        return "likely_supported", "AMD Ryzen AI processor"
    m = re.search(r"ryzen (?:threadripper )?(?:pro )?(?:\d )?(?:pro )?(\d)\d{2,3}", n)
    if m:
        series = int(m.group(1))
        if series >= 3:
            return "likely_supported", "AMD Ryzen %d000 series or later" % series
        if series == 2:
            return "unknown", "AMD Ryzen 2000 series: some models are supported, some are not"
        return "likely_unsupported", "AMD Ryzen 1000 series"
    return "unknown", "name not matched (Xeon, Celeron, Pentium, Athlon, ARM or other): needs a readiness result"


def facts(d):
    """Memory, cores, system disk, processor and virtual flag, from the audit when present."""
    a = d.get("audit")
    if not a:
        return {"audit_read": False, "ram_bytes": d.get("ram_bytes"), "cores": d.get("cores"),
                "system_disk_bytes": d.get("system_disk_bytes"), "cpu_name": d.get("cpu_name"), "virtual": None}
    si = a.get("systemInfo") or {}
    ram = si.get("totalPhysicalMemory")
    if ram is None:
        sizes = [m.get("size") for m in a.get("physicalMemory") or [] if m.get("size")]
        ram = sum(sizes) if sizes else None
    disk = next((x.get("size") for x in a.get("logicalDisks") or []
                 if (x.get("diskIdentifier") or "").upper().rstrip("\\") == "C:"), None)
    procs = [p.get("name") for p in a.get("processors") or [] if p.get("name")]
    vm_text = ("%s %s" % (si.get("manufacturer") or "", si.get("model") or "")).lower()
    return {"audit_read": True, "ram_bytes": ram, "cores": si.get("totalCpuCores"), "system_disk_bytes": disk,
            "cpu_name": procs[0] if procs else None, "virtual": any(w in vm_text for w in VM_WORDS)}


def classify(d, f):
    blockers = []
    if f["ram_bytes"] is not None and f["ram_bytes"] < 4 * GB * SLACK:
        blockers.append("Less than 4 GB memory")
    if f["cores"] is not None and f["cores"] < 2:
        blockers.append("Fewer than 2 cores")
    if f["system_disk_bytes"] is not None and f["system_disk_bytes"] < 64 * GB * SLACK:
        blockers.append("System disk under 64 GB")
    if d.get("readiness") == "blocked":
        blockers.append(d.get("readiness_reason") or "Readiness result says blocked")
    if blockers:
        return "blocked", blockers
    if d.get("readiness") == "ready":
        return "ready", []
    return "not_known", [NO_RECORD if f["audit_read"] else "Hardware audit not read"]


def gb(v):
    return None if v is None else round(v / GB, 1)


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = raw.get("params") or {}
    now, stale_h = p.get("now_ms"), p.get("stale_hours", 24)
    ranked, last_known, other_os = [], [], 0
    by_site, blocker_count = defaultdict(Counter), Counter()
    for d in raw.get("devices") or []:
        os_name = d.get("os") or d.get("operatingSystem")
        if not is_win10(os_name):
            other_os += 1
            continue
        f = facts(d)
        state, why = classify(d, f)
        hint, hint_why = cpu_hint(f["cpu_name"]) if f["audit_read"] or f["cpu_name"] else ("unknown", "hardware audit not read")
        notes = []
        if f["virtual"]:
            notes.append("Virtual machine: the processor name is the host's; Windows 11 also needs a virtual TPM")
        ltsc = "ltsc" in (os_name or "").lower()
        if ltsc:
            notes.append("LTSC edition: its support end date differs from other Windows 10 editions (see drmm-os-lifecycle)")
        seen = d.get("last_seen_ms", d.get("lastSeen"))
        age_h = round((now - seen) / 3600000.0, 1) if now and seen else None
        online = bool(d.get("online"))
        row = {"device_uid": d.get("device_uid"), "hostname": d.get("hostname"), "site": d.get("site"), "os": os_name,
               "device_type": d.get("device_type"), "online": online, "state": state, "reasons": why,
               "audit_read": f["audit_read"], "ram_gb": gb(f["ram_bytes"]), "cores": f["cores"],
               "system_disk_gb": gb(f["system_disk_bytes"]), "cpu_name": f["cpu_name"], "cpu_hint": hint,
               "cpu_hint_reason": hint_why, "virtual": f["virtual"], "ltsc": ltsc, "notes": notes,
               "last_seen_ms": seen, "last_seen_age_hours": age_h,
               "check_in_stale": bool(online and age_h is not None and age_h > stale_h)}
        site = d.get("site") or "unknown"
        if online:
            ranked.append(row)
            by_site[site][state] += 1
            for w in why if state == "blocked" else []:
                blocker_count[w] += 1
        else:
            last_known.append(row)
            by_site[site]["offline"] += 1
    move = {"ready": 0, "not_known": 1, "blocked": 2}
    cpu_order = {"likely_supported": 0, "unknown": 1, "likely_unsupported": 2}
    key = lambda r: (move[r["state"]], cpu_order[r["cpu_hint"]], r["site"] or "", r["hostname"] or "")
    ranked.sort(key=key)
    last_known.sort(key=key)
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    rows = ranked + last_known
    count = lambda rs, k, v: sum(1 for r in rs if r[k] == v)
    audited = [r for r in rows if r["audit_read"]]
    win10 = len(rows)
    if win10 == 0:
        verdict = {"colour": "green", "code": "none_left", "text": "No Windows 10 devices found in the scope"}
    elif not ranked:
        verdict = {"colour": "orange", "code": "only_offline",
                   "text": "%d Windows 10 devices remain, all offline: last-known data only, nothing online to move now" % win10}
    elif count(ranked, "state", "blocked"):
        verdict = {"colour": "red", "code": "blocked_online",
                   "text": "%d Windows 10 devices remain; %d online are blocked by hardware or a readiness result" % (win10, count(ranked, "state", "blocked"))}
    else:
        verdict = {"colour": "orange", "code": "remaining",
                   "text": "%d Windows 10 devices remain; none online is blocked by the audit minimums" % win10}
    out = {"coverage": {"devices_given": len(raw.get("devices") or []), "matched": raw.get("matched"), "windows_11": raw.get("windows_11"),
                        "windows_10": win10, "windows_10_online": len(ranked), "windows_10_offline": len(last_known),
                        "not_windows_10": other_os, "audits_read": count(rows, "audit_read", True),
                        "audits_not_read": count(rows, "audit_read", False),
                        "ready": count(ranked, "state", "ready"), "blocked": count(ranked, "state", "blocked"),
                        "readiness_not_known": count(ranked, "state", "not_known"),
                        "offline_blocked": count(last_known, "state", "blocked"),
                        "offline_not_known": count(last_known, "state", "not_known"),
                        "cpu_likely_supported": count(audited, "cpu_hint", "likely_supported"),
                        "cpu_likely_unsupported": count(audited, "cpu_hint", "likely_unsupported"),
                        "cpu_unknown": count(audited, "cpu_hint", "unknown"),
                        "virtual": count(rows, "virtual", True), "ltsc": count(rows, "ltsc", True),
                        "check_in_stale": count(ranked, "check_in_stale", True), "stale_hours": stale_h},
           "verdict": verdict, "ranked": ranked, "last_known": last_known,
           "by_site": [{"site": s, "ready": c["ready"], "not_known": c["not_known"], "blocked": c["blocked"],
                        "offline": c["offline"], "total": sum(c.values())}
                       for s, c in sorted(by_site.items(), key=lambda kv: (-sum(kv[1].values()), kv[0]))],
           "by_blocker": [{"blocker": b, "devices": n} for b, n in blocker_count.most_common()]}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
