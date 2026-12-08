# Job and Automation Run Review — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Job and Automation Run Review v0.1.0 · last updated 29 Oct 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading job results and the activity log for the whole account, 7 days. Expect several minutes. This Skill only reads.
Tip: say "drmm-job-and-automation-run-review readme" for the full guide and all parameters.
```

# Job and Automation Run Review: whole account
**29 Oct 2026 16:10 UTC** · window read: 24 Oct to 29 Oct (5 of 7 days) · 96 jobs read

## 🟠 One Component looks broken, two failures sit on offline devices
**Disk Cleanup [WIN]** failed **9 of 14** runs on **6** online devices across 3 sites.

## Components that failed
| Component | Runs | Failures | Rate | Devices | Sites | Verdict | Top error |
|---|---|---|---|---|---|---|---|
| Disk Cleanup [WIN] | 14 | 9 | 0.64 | 6 | 3 | Looks like the Component | Access denied |

---
**Coverage:** Job and Automation Run Review v0.1.0 (alpha) · window read 24–29 Oct of 7 days requested · 96 jobs read, 0 unread · activity log read in 4 pages, complete · thresholds 3 devices, 0.5 rate, 2 repeats
