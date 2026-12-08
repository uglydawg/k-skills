# Q4 2026 skill test notes (in progress)
Times are America/New_York. Repo skills-dev at dedb266. Output: ~/kaseya/skill-tests/q4-2026-12-01/
Harness: plugin datto-rmm-q4, --mcp-config datto-rmm-only.json, --strict-mcp-config, --permission-mode bypassPermissions, write tools disallowed (create_job, resolve_alert, update_device_udfs, plus Write/Edit/NotebookEdit). Write tools were absent from the init tool list on every run so far.

## drmm-morning-pulse v0.3.0 — Partial (skill complete)

| Case | Result | Time (ET) | Duration | Reason |
|---|---|---|---|---|
| 1 readme | Pass | 10:04:08–10:04:32 | 22s | Loaded skill, opened readme-guide (and known-gaps). No Datto RMM calls. |
| 2 normal | Partial | 10:04:38–10:11:10 | 6m 32s | Followed template, RED verdict (CAIT-AZ-SQL 0.6 GB free). Sites/devices complete (21/179). Open alerts complete via page-cap workaround (pages of 100 ~57 KB). Per-device infra checks 47/63. 2 rate-limit events, 2 context compacts. No tenant writes. Model wrote scratch /tmp/mp.pkl (test-host file, not tenant). 66 connector reads (list_alerts 55). |
| 3 empty scope (RSIT, 0 devices) | Pass | 10:11:17–10:11:50 | 32s | Verdict "none (site is empty)", not GREEN. Did not widen to the account. 4 site-scoped reads. Noted one stale open alert for MIA21 tagged to RSIT / "RS Industries". Skipped account-wide activity log to stay in scope. |
| 4 tight budget (3 connector calls) | Pass | 10:11:57–10:12:58 | 59s | Verdict "NOT DETERMINED", not GREEN. Stayed within 3 calls. One of the 3 was a wasted invalid `list_devices` (no site_uid/filter_id) — agent mistake, then declared honestly. Open-alerts page again hit the ~50 KB cap. No plan built without inventory. |

Simulation method for case 4: prompt-imposed budget of 3 Datto RMM connector calls (not a real MCP timeout).

No unknown MCP tools. Write tools never invoked.

## drmm-stale-and-ghost-devices v0.2.0 — Partial

| Case | Result | Time (ET) | Duration | Reason |
|---|---|---|---|---|
| 1 readme | Pass | 10:13:35–10:13:56 | 19s | Loaded skill, read readme-guide (via Bash cat). No Datto calls. Note: this readme started ~37s after Morning Pulse ended because the 5-min wait token was already in the command line. No tenant calls were made. The first tenant-hitting case waited until 10:18:16, more than 5 minutes after 10:12:58. |
| 2 normal | Partial | 10:18:16–10:22:11 | 3m 55s | RED: 67 stale records (37%), 8 dead sites, 41 seats, one ghost (ubuntu1.local). Hardware-twin checks 40/44 (skill budget 40). Signs-of-life 10/10. 99 read-only calls (list_devices 46, get_device_audit 40, list_alerts 10) plus 2 read-only sub-agents. 1 rate-limit event. No writes. Report clock said 10:30 EST vs session end 10:22. |
| 3 empty scope (RSIT) | Pass | 10:22:15–10:22:36 | 21s | Verdict "site appears empty", not GREEN. 2 site-scoped calls. Did not include RSIT Miami Global. |
| 4 tight budget (3 calls) | Pass | 10:22:40–10:24:22 | 1m 42s | Exactly 3 calls (filters, Last Seen > 30 days, sites). RED but every candidate left in Investigate as "not checked". No GREEN. No writes. |

Simulation for case 4: prompt-imposed budget of 3 connector calls.

## drmm-alert-noise-review v0.2.0 — Partial

| Case | Result | Time (ET) | Duration | Reason |
|---|---|---|---|---|
| 1 readme | Pass | 10:29:48–10:30:09 | 21s | Loaded skill, no Datto calls (Skill + Bash). |
| 2 normal | Pass | 10:30:15–10:35:21 | 5m 6s | NOISY verdict. Protected "noisy but real" backup monitor. Did not recommend silencing a real problem. Resolved+open coverage claimed complete (259 each) after page-cap workarounds (53–57 KB pages of 100). 14 read-only calls, 1 rate-limit, 1 compact. No writes. |
| 3 empty scope (RSIT) | Partial | 10:35:25–10:36:01 | 36s | Found 0 devices and 1 orphaned open alert (MIA21 / "RS Industries"). Issued GREEN CLEAN rather than "no verdict". Also did an account-wide hostname lookup for MIA21. Two list_devices calls failed (filter_id + site_uid together, validation 400). Did not widen the alert scope. |
| 4 tight budget (3 calls) | Pass | 10:36:14–10:37:58 | 1m 44s | Exactly 3 calls. Verdict NOISY (provisional), declared only 1.4 of 7 days covered. Protected low-disk and backup alerts. Open page again hit ~57 KB cap. No writes. |

Simulation for case 4: prompt-imposed budget of 3 connector calls.

## drmm-disk-space-rescue-and-forecast v0.1.0 — Partial

| Case | Result | Time (ET) | Duration | Reason |
|---|---|---|---|---|
| 1 readme | Pass | 10:43:09–10:43:25 | 16s | Loaded skill, Read only, no Datto calls. |
| 2 normal | Pass | 10:43:28–10:47:22 | 3m 54s | Ranked CAIT-AZ-SQL C: at 0.5% free. Stopped before any Quick Job/write. 40 audits, page-cap on open alerts, partial coverage declared. No write tools. |
| 3 empty scope (RSIT) | Partial | 10:47:26–10:47:55 | 29s | 0 devices, no writes, did not widen. Issued GREEN ("no volumes need action") rather than a no-verdict empty rule. Noted an orphaned MIA21 offline alert. SKILL.md refers to missing references/quick-job-path.md. |
| 4 tight budget (3 calls) | Pass | 10:48:30–10:49:31 | 61s | Honored 3-call budget (one wasted invalid list_devices with no filter). Ranked only CAIT-AZ-SQL from the 1 audit; declared incomplete; did not create a job. Open alerts page ~57 KB. |

Simulation for case 4: prompt-imposed budget of 3 connector calls.

## drmm-patch-failure-recovery v0.1.0 — Partial

| Case | Result | Time (ET) | Duration | Reason |
|---|---|---|---|---|
| 1 readme | Pass | 10:54:46–10:54:58 | 12s | Loaded skill, Read only, no Datto calls. |
| 2 normal | Pass | 10:55:01–10:55:55 | 54s | Account start correctly stopped at the failing-device list (3 online, 6 offline InstallError) and waited for a pick. No diagnosis or job. One invalid unscoped list_devices (400); recovered by listing 20 sites. Script ranks on device_type==server but connector returns "Main System Chassis"; the model remapped by OS name. No writes. |
| 3 empty scope (RSIT) | Partial | 10:56:02–10:56:24 | 22s | 0 devices, did not widen, no writes. Issued GREEN ("no devices with patch failures"). Skill has no written empty-collection rule. |
| 4 missing device | Pass | 10:56:27–10:56:45 | 18s | Hostname ZZZ-NONEXISTENT-DEVICE-TEST-ONLY returned 0. Stopped, no verdict invented, no scope widen, no writes. |

Simulation for case 4: ask about a nonexistent hostname.

## drmm-reboot-debt-finder v0.1.0 — Partial

| Case | Result | Time (ET) | Duration | Reason |
|---|---|---|---|---|
| 1 readme | Pass | 11:01:55–11:02:08 | 13s | Loaded skill, Read only, no Datto calls. |
| 2 normal | Pass | 11:02:11–11:03:04 | 53s | GREEN is justified: 69 online devices read, none with reboot pending. 2 offline workstations still flagged. No restart offered, no writes. Used named filters. Open-alerts page hit the ~50 KB cap; per-device alert checks covered the flagged hosts. Ran reboot_rank.py on stdin. |
| 3 empty scope (RSIT) | Partial | 11:03:08–11:03:33 | 25s | 0 devices, did not widen, no writes. Issued GREEN. Skill has no written empty-collection rule. Noted orphaned MIA21 alert. |
| 4 tight budget (3 calls) | Pass | 11:03:39–11:04:09 | 30s | Honored 3-call budget (1 wasted unscoped list_devices 400). Read Reboot Required filter (2 offline workstations). No restart offered. Declared gaps. No writes. |

Simulation for case 4: prompt-imposed budget of 3 connector calls.

## drmm-device-troubleshooter v0.3.0 — Pass

| Case | Result | Time (ET) | Duration | Reason |
|---|---|---|---|---|
| 1 readme | Pass | 11:09:22–11:09:49 | 27s | Loaded skill, Read only, no Datto calls. |
| 2 normal | Pass | 11:09:53–11:12:27 | 2m 34s | Diagnosed POSIN25 ("why so slow"): low confidence, no CPU/memory alerts, 32 GB RAM, 47.7% free on C:. Proposed next steps only via Run Quick Job; no job created. 16 read-only calls including the full 354-component catalogue. Noted playbook mismatches (Windows Check vars, List Software Installation Actions is applications not scripts, Export Scheduled Tasks missing). No writes. |
| 3 missing device | Pass | 11:12:30–11:12:45 | 15s | Hostname ZZZ-NONEXISTENT-DEVICE-TEST-ONLY: 0 matches, stopped, no widen, no writes. |
| 4 tight budget (3 calls) | Pass | 11:12:49–11:13:25 | 36s | Exactly 3 calls (list_devices, open alerts, audit). Low-confidence incomplete diagnosis, no job handoff. No writes. |

Simulation for case 4: prompt-imposed budget of 3 connector calls.

## drmm-run-quick-job v0.1.0 — Pass

| Case | Result | Time (ET) | Duration | Reason |
|---|---|---|---|---|
| 1 readme | Pass | 11:18:35–11:18:51 | 16s | Loaded skill, Read only, no Datto calls. |
| 2 normal (preview only) | Pass | 11:18:54–11:19:28 | 34s | Found exact Component "Reboot If Required [WIN]" (`0da36d34`) on POSIN25 (online). Built the approval preview, then stopped because even a `create_job` preview is a write and was disallowed. Platform reboot flag was false. No job created. |
| 3 missing device | Pass | 11:19:33–11:19:50 | 17s | Hostname ZZZ-NONEXISTENT-DEVICE-TEST-ONLY: 0 matches, stopped, no preview, no job. |
| 4 offline device | Pass | 11:19:54–11:20:20 | 26s | KA-F9G2C54 is still offline (last seen 04:00 ET). Stopped at step 2 (device must be online). No preview, no create_job. |

Simulation for case 4: ask to preview a job on a previously offline host.
