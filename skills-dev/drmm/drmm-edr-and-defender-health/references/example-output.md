# EDR and Defender Health — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
EDR and Defender Health v0.2.0 · last updated 9 Dec 2026 · reads first, hands fixes to Run Quick Job · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading antivirus records and the Datto EDR filter for Northwind Legal. Expect a minute. Nothing runs from this Skill: each fix waits for your yes in Run Quick Job.
Tip: say "drmm-edr-and-defender-health readme" for the full guide and all parameters.
```

# EDR and Defender Health: Northwind Legal
**9 Dec 2026 15:30 UTC** · 9 of 9 devices read · 8 online · 1 offline · 1 check-in stale

## 🔴 1 server and 1 workstation online have protection that is not healthy
**NWL-SRV02** reports Windows Defender as **not running**.

## Not healthy (online)
| # | Device | Site | Type | Product | Status | EDR filter | Last check-in | Why it ranks here | Next |
|---|---|---|---|---|---|---|---|---|---|
| 1 | NWL-SRV02 | Northwind Legal | Server | Windows Defender Antivirus | NotRunning | no | 10 min ago | Protection is not running | Run request |
| 2 | NWL-WS03 | Northwind Legal | Workstation | Mcafeee Total Protection | RunningAndNotUpToDate | no | 3 days ago (check-in stale) | Running but not up to date | Report only |

## No data and coverage gaps
1 device reports no antivirus data. Ask drmm-security-coverage-gaps.

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Run Defender maintenance on NWL-SRV02 | Fix | Windows Defender Maintenance — in your account | Your yes in Run Quick Job, and the hostname typed |

**To start:** reply "fix 1". I will hand it to Run Quick Job, which shows exactly what will run on NWL-SRV02 and waits for your yes.

## Jobs run
None.

---
**Coverage:** EDR and Defender Health v0.2.0 (alpha) · 9 of 9 devices read · filters Datto EDR, All Server O/S · tamper protection, definition age and last scan not visible through the connector · first cut: Microsoft Defender and Datto AV/EDR
