# Rogue and Competing Tool Cleanup — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Rogue and Competing Tool Cleanup v0.1.0 · last updated 29 Oct 2026 · reads first, acts only after your yes · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the software lists and software filters for Northwind Legal. Expect a minute. Nothing is removed unless you approve it.
Tip: say "drmm-rogue-and-competing-tool-cleanup readme" for the full guide and all parameters.
```

# Rogue and Competing Tool Cleanup: Northwind Legal
**29 Oct 2026 15:05 UTC** · 9 devices, 9 software lists read · lists up to 24 hours old

## 🟠 Two devices have leftovers you named, one has a remote tool nobody expected
**NWL-SRV01** and **NWL-WS07** still have ConnectWise Automate, which you said should be gone.

## Found (online)
| # | Device | Site | Type | Tool installed | Label | Why it ranks here |
|---|---|---|---|---|---|---|
| 1 | NWL-SRV01 | Northwind Legal | Server | LabTech Software Agent | Expected leftover | Leftover from a migration you named |
| 2 | NWL-WS07 | Northwind Legal | Workstation | LabTech Software Agent | Expected leftover | Leftover from a migration you named |
| 3 | NWL-WS03 | Northwind Legal | Workstation | AnyDesk 8.0 | Unexpected | Remote-access tool |

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Remove ConnectWise Automate from NWL-SRV01 | Fix | ConnectWise Automate uninstaller — in your account | Your yes, tool name and hostname typed |

**To start:** reply "remove 1 connectwise automate". I will show exactly what will run on NWL-SRV01 and wait for your yes.

---
**Coverage:** Rogue and Competing Tool Cleanup v0.1.0 (alpha) · 9 of 9 software lists read · catalogue: 108 products · installed, not necessarily running · expected gone: ConnectWise Automate
