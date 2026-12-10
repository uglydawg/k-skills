# Close-out Sweep — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Close-out Sweep v0.1.0 · last updated 29 Oct 2026 · reads first, writes only after your yes · Datto RMM and Autotask
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading open alerts for Northwind Legal, checking whether each condition is over and finding the tickets. Expect a few minutes. Nothing is resolved or written unless you approve the list.
Tip: say "trifecta-close-out-sweep readme" for the full guide and all parameters.
```

# Close-out Sweep: Northwind Legal
**29 Oct 2026 17:10 UTC** · 14 open alerts read

## 🟠 Nine alerts have proof they can be closed, five must stay open
## Proposed list (9 of 9, batch b-31)
| ☑ | Device | Site | Alert type | Proof | Ticket | Will do |
|---|---|---|---|---|---|---|
| ☑ | NWL-SRV02 | Northwind Legal | Offline | NWL-SRV02 is online as of 17:08 UTC | T20261029.0012 | Resolve alert; add note |
| ☑ | NWL-WS07 | Northwind Legal | Patch | The patch is installed on NWL-WS07 as of 17:08 UTC | none | Resolve alert |

---
**Coverage:** Close-out Sweep v0.1.1 (alpha) · 14 alerts read (cap 100) · resolved alerts capped at 50 per device · tickets found 6 of 9 · closing tickets waits for the Autotask team
