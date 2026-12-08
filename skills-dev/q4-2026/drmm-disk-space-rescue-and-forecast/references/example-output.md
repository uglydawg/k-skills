# Disk Space Rescue and Forecast — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Disk Space Rescue and Forecast v0.2.0 · last updated 8 Dec 2026 · reads first, hands fixes to Run Quick Job · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading disks and disk alerts for Northwind Legal. Expect a few minutes. Nothing runs from this Skill: each step waits for your yes in Run Quick Job.
Tip: say "drmm-disk-space-rescue-and-forecast readme" for the full guide and all parameters.
```

# Disk Space Rescue: Northwind Legal
**29 Oct 2026 14:05 UTC** · 9 devices, 14 volumes read · open alerts, resolved 7 days · Coverage below

## 🔴 One server needs action now, two volumes are below the warning level
**NWL-SRV02 C:** has **3.1% free (14 GB of 450 GB)**, disk alerts fired on **5 different days** this week and one is still open. No forecast: one data point.

## Ranked
| # | Device | Site | Type | Vol | Free | Left | Days to full | Why |
|---|---|---|---|---|---|---|---|---|
| 1 | NWL-SRV02 | Northwind Legal | Server | C: | 3.1% | 14 GB of 450 GB | no forecast | Below 5%; disk alerts on 5 days |
| 2 | NWL-SRV01 | Northwind Legal | Server | D: | 8.4% | 42 GB of 500 GB | no forecast | Below 10% |
| 3 | NWL-WS07 | Northwind Legal | Workstation | C: | 9.2% | 22 GB of 238 GB | no forecast | Below 10% |

## Last known (offline)
| Device | Site | Vol | Free | Last reported |
|---|---|---|---|---|
| NWL-WS12 | Northwind Legal | C: | 4.0% | 14 Oct 2026 |

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Find what fills C: on NWL-SRV02 | Diagnose | Get Largest Files and Folders — in your account | Your yes in Run Quick Job |
| 2 | Free space on NWL-SRV02 | Fix | Disk Cleanup — in your account | Your yes in Run Quick Job, and the hostname typed |

**To start:** reply "rescue 1". I will hand the first step to Run Quick Job, which shows exactly what will run on NWL-SRV02 and waits for your yes.

## Jobs run
None.

---
**Coverage:** Disk Space Rescue and Forecast v0.2.0 (alpha) · 9 of 9 devices read · open alerts 6 (cap 100), resolved 7 days · forecast not available (no predicted-date monitor on these devices) · 1 device offline, listed apart · defaults

## After the user replies "rescue 1" (run request)

```
Run request
From: Disk Space Rescue and Forecast v0.2.0
Device: NWL-SRV02 · UID 5e6f7a8b · site Northwind Legal
Component: Get Largest Files and Folders on Disk (DattoSize) · UID a1b2c3d4
Variables: drive = C, depth = 2, UDF = (empty)
Finding: C: free space 3.1 % on NWL-SRV02
Verify with: none: diagnose step
Why this Component: lists the largest folders and files on C:; changes nothing on the device
Read at: 29 Oct 2026 14:32 UTC
```

Opening drmm-run-quick-job with this request. It reads NWL-SRV02 again, shows the preview and waits for your yes.
