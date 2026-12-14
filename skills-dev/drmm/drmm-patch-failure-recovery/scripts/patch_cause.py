#!/usr/bin/env python3
"""Map patch failures to one cause and an ordered set of steps for Patch Failure Recovery.
The rules come from Patch Posture and the Device Troubleshooter; nothing here is new judgement.

Mode "device" (default). Input JSON:
  {"device": {"hostname", "online", "reboot_required", "patch_status", "device_type",
              "system_free_pct" (number|null), "disk_warn" (default 10), "servicing_corruption" (bool)},
   "patches": [{"kb","title","install_status"}],
   "alerts":  [{"result_code","patch","timestamp_ms"}],
   "steps_done": ["restart_pending", ...]}      # causes whose step already ran and was checked
Mode "list": {"mode": "list", "devices": [{"hostname","site","device_type","online","patch_status"}]}
"""
import json
import re
import sys
from collections import Counter

CODES = {
    "0x80070070": ("disk_full", "Not enough disk space"),
    "0x80073712": ("component_store", "Windows component store is corrupt"),
    "0x800f081f": ("component_store", "Update source files could not be found"),
    "0x80070643": ("generic_installer", "Installation failed (generic installer failure)"),
}
STEPS = {
    "restart_pending": ("Restart the device", "Reboot if Required", "Restart: unsaved work is lost"),
    "disk_full": ("Free space on the system volume", "Disk Cleanup (or drmm-disk-space-rescue-and-forecast)", "Deletes temporary and cache files; Recycle Bin off"),
    "component_store": ("Scan Windows system files, then repair if damage is found", "Windows Check (DISM-SFC-CHKDSK) with usrFixIssues 0, then 1", "Heavy CPU and disk for up to an hour"),
    "windows_update_state": ("Reset Windows Update components", "Windows Update Toolkit", "Low disruption; partly reversible"),
    "generic_installer": ("Check the product's own setup log", None, "No Component fits: suggestion for a technician"),
    "unknown": ("Hand the result code to a technician", None, "No Component fits"),
}
ORDER = ["restart_pending", "disk_full", "component_store", "windows_update_state", "generic_installer", "unknown"]
FAIL = re.compile(r"FAIL|ERROR", re.I)
HEX = re.compile(r"0x[0-9a-fA-F]{8}")


def listing(raw):
    rows = [d for d in raw["devices"] if d.get("patch_status") == "InstallError"]
    on = sorted((d for d in rows if d.get("online")), key=lambda d: (0 if d.get("device_type") == "server" else 1, d["hostname"]))
    off = sorted((d for d in rows if not d.get("online")), key=lambda d: d["hostname"])
    for i, d in enumerate(on, 1):
        d["rank"] = i
    return {"coverage": {"devices": len(raw["devices"]), "install_error_online": len(on), "install_error_offline": len(off)},
            "ranked": on, "last_known": off}


def diagnose(raw):
    dev, patches, alerts = raw["device"], raw.get("patches", []), raw.get("alerts", [])
    done = set(raw.get("steps_done", []))
    warn = dev.get("disk_warn", 10)
    failed = [p for p in patches if FAIL.search(p.get("install_status") or "")]
    norm = [str(a["result_code"]).strip().lower() for a in alerts if a.get("result_code")]
    codes = Counter(c for c in norm if HEX.fullmatch(c))
    causes = {}

    def add(cause, why):
        causes.setdefault(cause, []).append(why)

    if dev.get("reboot_required") or dev.get("patch_status") == "RebootRequired":
        add("restart_pending", "A restart is pending")
    free = dev.get("system_free_pct")
    if free is not None and free < warn:
        add("disk_full", "System volume has %.1f%% free (below %g%%)" % (free, warn))
    if dev.get("servicing_corruption"):
        add("component_store", "Servicing corruption reported")
    unexplained = []
    for code, n in codes.items():
        cause, text = CODES.get(code, ("unknown", None))
        add(cause, "%s seen %d time(s)%s" % (code, n, ": " + text if text else " (not explained)"))
        if cause == "unknown":
            unexplained.append(code)
    if failed and not codes and not causes:
        add("windows_update_state", "%d failed patch entries with no result code" % len(failed))
    open_causes = [c for c in ORDER if c in causes and c not in done]
    if not open_causes and (failed or codes) and "windows_update_state" not in done:
        open_causes = ["windows_update_state"]
        causes["windows_update_state"] = ["Failures remain after the earlier steps"]
    steps = []
    for i, c in enumerate(open_causes, 1):
        s = STEPS[c]
        steps.append({"order": i, "cause": c, "step": s[0], "component": s[1], "impact": s[2], "evidence": causes[c]})
    cycle_at_risk = bool(dev.get("servicing_corruption")) or any(c in codes for c in ("0x80070070", "0x80073712", "0x800f081f"))
    return {"coverage": {"failed_patch_entries": len(failed), "alerts_with_code": sum(codes.values()),
                         "codes_seen": dict(codes), "unexplained_codes": unexplained,
                         "statuses_seen": sorted({p.get("install_status") for p in patches if p.get("install_status")})},
            "cycle_at_risk": cycle_at_risk, "online": bool(dev.get("online")),
            "primary_cause": open_causes[0] if open_causes else None, "steps": steps,
            "steps_done": sorted(done)}


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    out = listing(raw) if raw.get("mode") == "list" else diagnose(raw)
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
