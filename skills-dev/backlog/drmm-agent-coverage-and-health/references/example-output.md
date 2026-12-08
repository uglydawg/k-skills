# Agent Coverage and Health — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Agent Coverage and Health v0.1.0 · last updated 29 Oct 2026 · reads first, acts only after your yes · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading agent versions and online state for Northwind Legal. Expect a minute. Nothing runs on any device unless you approve it.
Tip: say "drmm-agent-coverage-and-health readme" for the full guide and all parameters.
```

# Agent Coverage and Health: Northwind Legal
**29 Oct 2026 15:50 UTC** · 9 devices read · 8 online · 1 offline

## 🟠 Two agents are behind, one reports no version
Newest seen in this scope is **4.4.2**. That is the newest in your devices, not necessarily the latest release.

## Agent versions in use
| Version | Devices |
|---|---|
| 4.4.2 | 5 |
| 4.3.9 | 2 |
| 4.2.1 | 1 |

## Needs a look (online)
| # | Device | Site | Type | Agent version | Why it ranks here |
|---|---|---|---|---|---|
| 1 | NWL-SRV02 | Northwind Legal | Server | 4.2.1 | 2 versions behind the newest seen |
| 2 | NWL-WS07 | Northwind Legal | Workstation | none | Online but no agent version reported |

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Run a direct health check on NWL-SRV02 | Diagnose | Agent Health Direct-Check — in your account | Your yes, a free UDF named |

---
**Coverage:** Agent Coverage and Health v0.1.0 (alpha) · 9 of 9 devices read · newest version seen 4.4.2, not the latest release · agent health only: coverage against the network is not available through the public API
