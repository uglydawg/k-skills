# EDR and Defender Health — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
EDR and Defender Health v0.1.0 · last updated 29 Oct 2026 · reads first, acts only after your yes · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading antivirus records, the EDR filter and Defender/EDR monitor alerts for Northwind Legal. Expect a minute. Nothing runs on any device unless you approve it.
Tip: say "drmm-edr-and-defender-health readme" for the full guide and all parameters.
```

# EDR and Defender Health: Northwind Legal
**29 Oct 2026 15:30 UTC** · 9 devices read · 8 online · 7 days of alerts

## 🔴 One server has protection that is not running, two workstations are out of date
**NWL-SRV02** reports Windows Defender as **not running**.

## Not healthy (online)
| # | Device | Site | Type | Product | Status | Why it ranks here | Next |
|---|---|---|---|---|---|---|---|
| 1 | NWL-SRV02 | Northwind Legal | Server | Windows Defender | NotRunning | Protection is not running | Maintenance Component |
| 2 | NWL-WS03 | Northwind Legal | Workstation | Mcafeee Total Protection | RunningAndNotUpToDate | Running but not up to date | Report only |

## No data and coverage gaps
1 device reports no antivirus data. Ask drmm-security-coverage-gaps.

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Run Defender maintenance on NWL-SRV02 | Fix | Windows Defender Maintenance — in your account | Your yes, hostname typed |

---
**Coverage:** EDR and Defender Health v0.1.0 (alpha) · 9 of 9 devices read · monitors seen: Defender tamper protection · definitions and scan state only from monitor alerts · first cut: Microsoft Defender and Datto EDR
