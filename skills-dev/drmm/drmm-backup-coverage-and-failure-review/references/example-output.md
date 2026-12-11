# Backup Coverage and Failure Review — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Backup Coverage and Failure Review v0.1.0 · last updated 10 Dec 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading software lists for 32 devices in site Lab East and backup alerts. Expect several minutes: one call per device. This Skill only reads.
Tip: say "drmm-backup-coverage-and-failure-review readme" for the full guide and all parameters.
```

# Backup Coverage and Failure Review: site Lab East
**10 Dec 2026 15:30 UTC** · 36 devices · 25 with a backup agent · Coverage below

## 🟠 1 open backup alert(s).
Every Windows device read has a backup agent. **7** Linux and macOS devices could not be confirmed. A backup agent being installed does not show that backups succeed.

## Backup alerts
| Status | Priority | Raised (UTC) | Device | Site | Ticket |
|---|---|---|---|---|---|
| open | Moderate | 18 Aug 03:02 | SQL9 | Lab East | T20260817.0117 |

## Two backup products
| Device | Site | Products |
|---|---|---|
| SQL9 | Lab East | Datto SIRIS/ALTO agent, Unitrends |

## Products found
| Product | Devices |
|---|---|
| Datto Backup Agent | 10 |
| Datto SIRIS/ALTO agent | 9 |

---
**Coverage:** Backup Coverage and Failure Review v0.1.0 (alpha) · site Lab East · 36 devices, 32 software lists read, 0 not read, 7 cut at 4 pages · 4 appliances or network devices set apart · 1 backup alert · agents default
