# Patch Failure Recovery — example output

Invented values. Shows the shape, not live data.

```
Patch Failure Recovery v0.2.0 · last updated 8 Dec 2026 · reads first, hands fixes to Run Quick Job · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the failing patches, patch alerts, disk and restart state for NWL-SRV02. Expect about a minute. Nothing runs from this Skill: each step waits for your yes in Run Quick Job.
Tip: say "drmm-patch-failure-recovery readme" for the full guide and all parameters.
```

# Patch Failure Recovery: NWL-SRV02
**29 Oct 2026 14:40 UTC** · Server · Northwind Legal · online · logged on: nobody

## 🔴 Most likely cause: the system volume is full — confidence high
KB5034441 failed **3 times** with **0x80070070** (not enough disk space) and C: has **3.1% free**. A restart is also pending.

## Evidence
- **Result code** 0x80070070 on 3 patch alerts, first seen 24 Oct
- **Disk** C: 3.1% free (14 GB of 450 GB)
- **Restart** pending on the device record

## Failing patches
| KB | Title | Status | Result code | First seen | Attempts |
|---|---|---|---|---|---|
| KB5034441 | Security update for Windows | Failed | 0x80070070 | 24 Oct 2026 | 3 |

## Next steps (in order)
| # | Step | Kind | Component | Impact | Needs |
|---|---|---|---|---|---|
| 1 | Restart NWL-SRV02 | Fix | Reboot if Required — in your account | **Restart: unsaved work is lost** | Your yes in Run Quick Job, hostname typed |
| 2 | Free space on C: | Fix | Disk Cleanup — in your account | Deletes temporary and cache files; Recycle Bin off | Your yes in Run Quick Job |

**To run the first step:** reply "run 1". I will hand it to Run Quick Job, which shows exactly what will run on NWL-SRV02 and waits for your yes.
**Note:** the result shows after the next patch cycle. Reply "check" afterwards.

## Jobs run
None.

---
**Coverage:** Patch Failure Recovery v0.2.0 (alpha) · patch alerts 3 (resolved 14 days) · patch list 6 entries, statuses seen: FAILED, INSTALLED · cause by rule: restart pending, then disk full · defaults
