# Job and Automation Run Review — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Job and Automation Run Review v0.2.0 · last updated 9 Dec 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the activity log for filter All Windows Servers, 3 days, and the status of 4 known jobs. Expect a few minutes. This Skill only reads.
Tip: say "drmm-job-and-automation-run-review readme" for the full guide and all parameters.
```

# Job and Automation Run Review: filter All Windows Servers
**9 Dec 2026 14:40 UTC** · window read: 6 Dec 14:00 to 9 Dec 14:00 (72 of 72 hours) · 18 job runs · 4 with a known outcome

## 🟠 2 of 4 known jobs failed; none looks like a broken Component yet
**Disk Cleanup [WIN]** failed on **2** devices; **NWL-SRV02** is offline now. 14 job runs have no known outcome.

## Failed jobs
| Device | Component | When (UTC) | Status | First error line | Device now |
|---|---|---|---|---|---|
| NWL-SRV01 | Disk Cleanup [WIN] | 8 Dec 21:05 | Failure | Access is denied. | online, check-in stale (52 h) |
| NWL-SRV02 | Disk Cleanup [WIN] | 8 Dec 21:05 | Failure | Access is denied. | offline now |

## Components that failed
| Component | Known runs | Failures | Rate | Devices | Sites | Verdict | Top error |
|---|---|---|---|---|---|---|---|
| Disk Cleanup [WIN] | 3 | 2 | 0.67 | 2 | 1 | Mixed or too few runs to say | Access is denied. |

---
**Coverage:** Job and Automation Run Review v0.2.0 (alpha) · window 6–9 Dec UTC requested, 72 of 72 hours read · 4 pages, complete · 171 rows (0 user rows) · 171 summaries cut · 18 job runs, 4 with a known outcome · 4 job statuses read, 0 not found in the activity log · thresholds 3 devices, 0.5 rate, 2 repeats
