# Agent Coverage and Health — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Agent Coverage and Health v0.2.0 · last updated 9 Dec 2026 · reads first, hands checks to Run Quick Job · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading devices, check-in times and agent versions for Northwind Legal. Expect a minute. Nothing runs from this Skill: each check waits for your yes in Run Quick Job.
Tip: say "drmm-agent-coverage-and-health readme" for the full guide and all parameters.
```

# Agent Coverage and Health: Northwind Legal
**9 Dec 2026 15:50 UTC** · 9 of 9 devices read · 6 online · 2 offline · 1 without an agent

## 🟠 3 online devices need a look; 1 long offline
Newest seen in this scope is **15.2.0.12507**. That is the newest in your devices, not necessarily the latest release.

## Agent versions in use
| Version | Devices |
|---|---|
| 15.2.0.12507 | 5 |
| 4.4.11965.11965 | 1 |

## Needs a look (online)
| # | Device | Site | Type | Agent version | Last check-in | Why it ranks here |
|---|---|---|---|---|---|---|
| 1 | NWL-SRV02 | Northwind Legal | Server | 15.2.0.12507 | 6.2 days ago | Online, but last check-in 6.2 days ago |
| 2 | NWL-WS07 | Northwind Legal | Workstation | not in software list | 2 hours ago | No "Datto RMM" row in the software list |
| 3 | NWL-WS03 | Northwind Legal | Workstation | 4.4.11965.11965 | 1 hour ago | 1 version behind the newest seen |

## Offline
| Device | Site | Type | Agent version | Last reported |
|---|---|---|---|---|
1 device offline more than 30 days: hand to drmm-stale-and-ghost-devices.

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Run a direct health check on NWL-SRV02 | Diagnose | Agent Health Direct-Check [WIN] — in your account | Your yes in Run Quick Job |

**To start:** reply "check 1". I will hand it to Run Quick Job, which shows exactly what will run on NWL-SRV02 and waits for your yes.

## Jobs run
None.

---
**Coverage:** Agent Coverage and Health v0.2.0 (alpha) · 9 of 9 devices read · software lists read 6 of 6 online agent devices · newest version seen 15.2.0.12507, not the latest release · 1 without an agent set apart · agent health only: coverage against the network is not available through the public API
