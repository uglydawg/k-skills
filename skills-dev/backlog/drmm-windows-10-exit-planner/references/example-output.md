# Windows 10 Exit Planner — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Windows 10 Exit Planner v0.1.0 · last updated 29 Oct 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading operating systems and hardware audits for Northwind Legal. Expect a minute. This version only reads.
Tip: say "drmm-windows-10-exit-planner readme" for the full guide and all parameters.
```

# Windows 10 Exit Planner: Northwind Legal
**29 Oct 2026 17:30 UTC** · 9 devices read · 4 Windows 10 · audits up to 24 hours old

## 🟠 Four Windows 10 devices remain: one is blocked, three need a readiness check
## Order of moves (online)
| # | Device | Site | State | Why |
|---|---|---|---|---|
| 1 | NWL-WS03 | Northwind Legal | Not known | TPM, Secure Boot and CPU support are not in the device record |
| 2 | NWL-WS09 | Northwind Legal | Blocked | Less than 4 GB memory |

---
**Coverage:** Windows 10 Exit Planner v0.1.0 (alpha) · 4 of 4 hardware audits read · TPM, Secure Boot and CPU support not in the record · ESU status not visible
