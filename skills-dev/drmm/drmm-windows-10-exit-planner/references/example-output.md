# Windows 10 Exit Planner — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Windows 10 Exit Planner v0.2.0 · last updated 9 Dec 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the Windows 10 devices and their hardware audits for Northwind Legal. Expect a minute. This Skill only reads.
Tip: say "drmm-windows-10-exit-planner readme" for the full guide and all parameters.
```

# Windows 10 Exit Planner: Northwind Legal
**9 Dec 2026 17:30 UTC** · 4 of 4 Windows 10 devices read · 3 online · 1 offline · audits up to 24 hours old

## 🔴 Four Windows 10 devices remain: one online is blocked, two need a readiness check
**NWL-WS09** has less than 4 GB memory. No device is ready: no readiness results were supplied.

## Order of moves (online)
| # | Device | Site | State | Processor hint | Why | Last check-in |
|---|---|---|---|---|---|---|
| 1 | NWL-WS03 | Northwind Legal | Not known | Likely supported (Intel Core 10th generation) | TPM, Secure Boot and CPU support are not in the device record | 1 hour ago |
| 2 | NWL-WS05 | Northwind Legal | Not known | Unknown (Xeon) | Virtual machine: needs a virtual TPM | 2 days ago (check-in stale) |
| 3 | NWL-WS09 | Northwind Legal | Blocked | Likely not supported (Intel Core 6th generation) | Less than 4 GB memory | 1 hour ago |

## Next steps
Run the account's Windows 11 readiness Component on NWL-WS03 and NWL-WS05 through Run Quick Job, one device per run, and paste the results here. Plan a replacement for NWL-WS09.

---
**Coverage:** Windows 10 Exit Planner v0.2.0 (alpha) · 4 of 4 Windows 10 devices read · 4 of 4 hardware audits read · 1 online with check-in stale · TPM, Secure Boot and prior readiness results not readable through the connector · processor support from the name only · ESU status not visible
