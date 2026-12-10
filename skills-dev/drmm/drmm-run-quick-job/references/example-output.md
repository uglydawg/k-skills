# Run Quick Job — example output

Invented values. Hostnames, sites and IDs are made up. Shows the shape, not live data.

Prompt: *drmm-run-quick-job "NWL-SRV02" "Disk Cleanup" finding "C: free space 4.1 %"*

**Start-up note** — its own chat message, before the first Datto RMM call:

```
Run Quick Job v0.1.0 · last updated 18 Nov 2026 · reads first, acts only after your yes · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: checking the Component and the device. Expect under a minute before the preview. Nothing runs unless you approve it.
Tip: say "drmm-run-quick-job readme" for the full guide and all parameters.
```

**Preview** (written in the chat, after the three checks pass):

> **Step: free disk space** on **NWL-SRV02** (Northwind Legal · online · server · logged on: none)
> - Component: **Disk Cleanup [WIN]** (in your account) · UID `5f3a91c2-…`
> - Variables: `usrBrowserCaches` = true · `usrUpdateCache` = true · `usrRecycleBin` = false · `usrCrashdumps` = false
> - What it does: deletes temporary and cache files. What it changes: files are removed and cannot be restored.
> - Disruption: none · Reversible: no · The job appears in the device's activity log.
> - Finding it should change: C: free space 4.1 % (audit `logicalDisks`)
> - Preview: `req-7d21`
>
> Run free disk space on NWL-SRV02? (yes / no)

After the user's yes (card button): `Yes, run free disk space on NWL-SRV02 (preview req-7d21)`.

**Report:**

# Run Quick Job: Disk Cleanup [WIN] on NWL-SRV02
**18 Nov 2026 14:20 UTC** · server · Northwind Legal · online · logged on: none · asked by: the user

## 🟢 Finding cleared: C: free space rose from 4.1 % to 11.8 %
The job finished with status Success. Free space on C: was read again at 14:27 UTC from the audit and is now **11.8 %** (before: **4.1 %**, read 14:20). The audit can lag, so a second look in a few minutes is worth it.

---

## The run
| Step | Result |
|---|---|
| 1 Component in the account | Found: Disk Cleanup [WIN] · `5f3a91c2` · category scripts |
| 2 Device online now | Online as of 14:20 UTC |
| 3 OS supported | Component is [WIN]; device runs Windows Server 2022 |
| 4 Approved | By the user in chat · card button |
| 5 Job | Success · job `a81c04e7` |
| 6 Verified | Cleared: audit `logicalDisks` C: free space, 4.1 % → 11.8 % |

## Start with
Look at NWL-SRV02 again in 10 minutes to confirm the audit settled.

## Ask next
- What else is waiting on a restart on NWL-SRV02? (`drmm-reboot-debt-finder`)
- What changed on NWL-SRV02 this week? (`drmm-device-timeline`)
- Which other servers at Northwind Legal are under 10 % free? (`drmm-disk-space-rescue-and-forecast`)

## Jobs run
| Time | Step | Component | Device | Approved by | How | Job UID | Result |
|---|---|---|---|---|---|---|---|
| 18 Nov 14:22 | Free disk space | Disk Cleanup [WIN] | NWL-SRV02 | the user in chat | card button | `a81c04e7` | Success; C: free 4.1 % → 11.8 % |

---
**Coverage:** Run Quick Job v0.1.0 (alpha) · device read at 14:20 UTC · 2 Component pages read · finding named · the connector records the job and the API user, not the agent or the approving person; the activity log shows the job · no gaps · no non-default parameters

---

## A stopped run (same prompt, device offline)

# Run Quick Job: Disk Cleanup [WIN] on NWL-SRV02
**18 Nov 2026 14:20 UTC** · server · Northwind Legal · **offline** · asked by: the user

## ⚪ Not run: stopped at step 2
**NWL-SRV02 is offline.** Last reported 16 Nov 2026 09:14 UTC. Nothing was run and nothing changed on the device. Free space (4.1 %) is the last known value, not the current one.

## Jobs run
| Time | Step | Component | Device | Approved by | How | Job UID | Result |
|---|---|---|---|---|---|---|---|
| 18 Nov 14:20 | Free disk space | Disk Cleanup [WIN] | NWL-SRV02 | none | none | — | Not run: device offline (step 2) |
