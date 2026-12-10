# Rogue and Competing Tool Cleanup — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Rogue and Competing Tool Cleanup v0.2.0 · last updated 9 Dec 2026 · reads first, hands fixes to Run Quick Job · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the device lists, software lists and uninstaller Components for Northwind Legal. Expect a minute. Nothing is removed here; removals go to Run Quick Job and wait for your yes.
Tip: say "drmm-rogue-and-competing-tool-cleanup readme" for the full guide and all parameters.
```

# Rogue and Competing Tool Cleanup: Northwind Legal
**9 Dec 2026 15:05 UTC** · 9 software lists read of 9 devices in scope · 9 online · 0 offline

## 🟠 Two devices have leftovers you named, one has a remote tool nobody expected
**NWL-SRV01** and **NWL-WS07** still have ConnectWise Automate, which you said should be gone.

## Found (online)
| # | Device | Site | Type | Tool installed | Label | Uninstaller in your account | Why it ranks here |
|---|---|---|---|---|---|---|---|
| 1 | NWL-SRV01 | Northwind Legal | Server | LabTech Software Agent | Expected leftover | ConnectWise Automate (LabTech) Agent Uninstaller [WIN] | Leftover from a migration you named |
| 2 | NWL-WS07 | Northwind Legal | Workstation | LabTech Software Agent | Expected leftover | ConnectWise Automate (LabTech) Agent Uninstaller [WIN] | Leftover from a migration you named |
| 3 | NWL-WS03 | Northwind Legal | Workstation | AnyDesk 8.0 | Unexpected | None found | Remote-access tool |

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Remove ConnectWise Automate from NWL-SRV01 | Fix (Run Quick Job) | ConnectWise Automate (LabTech) Agent Uninstaller [WIN] — in your account | Your yes, tool name and hostname typed |
| 2 | Ask who uses AnyDesk on NWL-WS03 | Check | None in your account | Your answer |

**To start:** reply "remove 1 connectwise automate". I will write a run request for Run Quick Job, which shows exactly what will run on NWL-SRV01 and waits for your yes.

## Jobs run
None.

---
**Coverage:** Rogue and Competing Tool Cleanup v0.2.0 (alpha) · 9 of 9 software lists read · not read: 0 · not endpoints: 0 · Components read: 150, complete · catalogue: 108 products · installed, not necessarily running · expected gone: ConnectWise Automate
