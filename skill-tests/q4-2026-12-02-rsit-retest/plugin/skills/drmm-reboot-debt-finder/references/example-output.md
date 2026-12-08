# Reboot Debt Finder — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Reboot Debt Finder v0.1.0 · last updated 29 Oct 2026 · reads first, acts only after your yes · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading devices with a restart pending for Northwind Legal. Expect about a minute. Nothing restarts unless you approve it.
Tip: say "drmm-reboot-debt-finder readme" for the full guide and all parameters.
```

# Reboot Debt Finder: Northwind Legal
**29 Oct 2026 14:20 UTC** · 9 devices read · 8 online · 1 offline · window: not set

## 🟠 One server and two workstations are waiting on a restart
**NWL-SRV01** has patches pending and no restart in 30+ days. No maintenance window was given, so no device is marked "can restart now".

## Waiting on a restart (online)
| # | Device | Site | Type | Why it ranks here | Can restart |
|---|---|---|---|---|---|
| 1 | NWL-SRV01 | Northwind Legal | Server | Patches pending; no restart in 30+ days | Needs your window |
| 2 | NWL-WS07 | Northwind Legal | Workstation | No restart in 30+ days | User logged on: ask via notification |
| 3 | NWL-WS03 | Northwind Legal | Workstation | Restart pending | Window not known |

## Last known (offline)
| Device | Site | Type | Last reported |
|---|---|---|---|
| NWL-WS12 | Northwind Legal | Workstation | 14 Oct 2026 |

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Restart NWL-SRV01 | Fix | Reboot if Required — in your account | Your yes, window confirmed, hostname typed |
| 2 | Ask the user of NWL-WS07 to restart | Fix | Display Branded Toast Notification/Reboot — in your account | Your yes |

**To start:** reply "restart 1". I will show exactly what will run on NWL-SRV01 and wait for your yes.

## Jobs run
None.

---
**Coverage:** Reboot Debt Finder v0.1.0 (alpha) · 9 of 9 devices read · filters resolved: All Server O/S, All Desktop O/S, Reboot > 30 days · patch alerts 3 (cap 100) · restart time and waiting-since not available through the connector · window not set · 1 device offline, listed apart · defaults

## After the user replies "restart 1" (preview, shortened)

**Restart NWL-SRV01**
- Component: Reboot if Required `d4e5f6a7`
- Device: NWL-SRV01 · Northwind Legal · online · logged on: nobody · server
- Variables: none
- **The server restarts if a restart is pending. Unsaved work is lost.** Is this inside your maintenance window?
- Reversible: no. Appears in the device's activity log.
- Preview: `req-91c2`

Type NWL-SRV01 in chat to run this step, or "no" to skip it.
