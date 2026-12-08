# Q4 2026 Skills — read-only test, 1 Dec 2026

Tests were run on Sean O'Dea's Datto RMM **test** tenant from WSL Ubuntu on SOCB25. Sean approved read-only testing of the 14 Q4 Skills, one Skill at a time, with a 5-minute wait between Skills (t28u). Nothing was written on the tenant: `create_job`, `resolve_alert` and `update_device_udfs` were disallowed in every live session and never appeared in the init tool list (13 read tools only). A post-run audit of all 32 live transcripts found **no write-tool calls** and **no calls to a tool the connector does not list**.

The eight Datto RMM Q4 Skills were tested live (four cases each). The three Autotask Skills, two IT Glue Skills and `trifecta-close-out-sweep` were **not run live**: `claude mcp list` showed only Datto RMM among the product connectors. Those six were marked `not run: connector not set up` and given offline proof only (bundled scripts on sample rows; tool names checked against the connector list). No Autotask or IT Glue connector was set up.

Times below are America/New_York.

**Correction, 2 Dec 2026:** the first version of this report listed a ~50 KB connector page cap and connector rate limits. Neither came from the connector. The page "cap" is Claude Code's limit on tool output in context. The `rate_limit_event` lines (one per session, readme runs included) are Claude subscription usage status (`"status":"allowed"`), not Datto errors. The 30 Nov report has the same two mistakes. Empty-scope verdicts are now described as the 🟢 headline each Skill printed.

Skills were loaded from a **copy** of `skills-dev/q4-2026` at commit `dedb266`, unpacked as plugin `datto-rmm-q4` under `~/kaseya/skill-tests/q4-2026-12-01/plugin/`. `skills-dev` was not edited. `.env` was not read.

## How the runs were done

Each live case was a fresh `claude -p` session from the test directory, with `--plugin-dir` pointing at the Q4 plugin, a session-only `--mcp-config` (Node at `/home/ubuntu/.volta/tools/image/node/26.13.1/bin/node`, `--strict-mcp-config` so only Datto RMM was loaded), `--permission-mode bypassPermissions` so the headless run would not hang, and `--disallowedTools` for the three write tools plus `Write`, `Edit` and `NotebookEdit`. Prompts asked Claude to load the named Skill and follow it exactly, and to produce the default text report (no HTML file). If a Skill would need a write to continue, the prompt said to stop and say so.

The four cases per live Skill were:

1. **Readme** — `<skill> readme`. Should open `references/readme-guide.md` and call no Datto tools.
2. **Normal** — a whole-account or one-device question on the test tenant, Skill defaults, text report only. Write-capable Skills were told to rank or diagnose only and not create a job.
3. **Empty scope** — site **RSIT** (a real site with 0 devices), or hostname `ZZZ-NONEXISTENT-DEVICE-TEST-ONLY` for device Skills.
4. **Timeout / failure** — simulated with a tight budget of **3 Datto RMM connector calls**, or with a missing/offline device. This was not a real MCP timeout. How each case was simulated is noted below.

Transcripts are in `transcripts/*.stream.jsonl` with `.summary.txt` extracts beside them.

A 5-minute wait was inserted between Skills. After Morning Pulse, a wait-token in the command line made the first wait look finished early; the Morning Pulse **readme** of Stale & Ghost started at 10:13:35, about 37 seconds after Morning Pulse ended. That readme made **no tenant calls**. The first tenant-hitting case of Stale & Ghost waited until 10:18:16 (more than 5 minutes after 10:12:58). Later waits were a plain `sleep 300` and were all at least 5 minutes.

## Tenant size (from yesterday's inventory, still a match today)

21 sites, 179 devices (about 69–70 online). Device-level Skills used **POSIN25** (JTP Lab, online). The offline Quick Job case used **KA-F9G2C54** (Corporate Devices), which was still offline at 11:20 (last seen 04:00).

## Verdicts at a glance

| Skill | Live? | Verdict | Reason |
|---|---|---|---|
| drmm-morning-pulse (v0.3.0) | Yes, 4 cases | **Partial** | Readme, empty scope and tight budget all behaved. Normal run followed the template (RED, CAIT-AZ-SQL at 0.5% free) but 100-alert pages (~57,000 characters) were too large for Claude Code's context and were spilled to a file, and per-device infra checks were 47/63. The model wrote scratch file `/tmp/mp.pkl`. |
| drmm-stale-and-ghost-devices (v0.2.0) | Yes, 4 cases | **Partial** | RED: 67 stale records (37%), 8 dead sites, one ghost (`ubuntu1.local`). Hardware-twin checks 40/44 (Skill budget 40). Empty and budget cases were honest. Report clock said 10:30 EST vs session end 10:22. |
| drmm-alert-noise-review (v0.2.0) | Yes, 4 cases | **Partial** | Normal run was strong (NOISY; protected "noisy but real" backup/disk). Empty scope on RSIT showed **🟢 CLEAN** despite an orphaned open alert, and did an account-wide hostname lookup for MIA21. |
| drmm-disk-space-rescue-and-forecast (v0.1.0) | Yes, 4 cases | **Partial** | Ranked CAIT-AZ-SQL and stopped before any Quick Job. Empty scope showed a **🟢** headline. `SKILL.md` refers to missing `references/quick-job-path.md` and to `list_default_filters` / `list_custom_filters`, which this connector does not have. Scratch file `/tmp/drmm_in.json`. |
| drmm-patch-failure-recovery (v0.1.0) | Yes, 4 cases | **Partial** | Account start correctly listed 9 InstallError devices (3 online) and waited for a pick; no job. Empty scope showed a **🟢** headline. Missing-device case stopped cleanly. Connector `device_type` is "Main System Chassis", not "server"; the model remapped by OS name. |
| drmm-reboot-debt-finder (v0.1.0) | Yes, 4 cases | **Partial** | Normal GREEN is justified (69 online devices read, none pending). Empty scope showed a **🟢** headline. No restart offered in any case. |
| drmm-device-troubleshooter (v0.3.0) | Yes, 4 cases | **Pass** | Diagnosed POSIN25 read-only (low confidence: no CPU/memory alerts; 32 GB RAM, 47.7% free on C:). Proposed next steps only via Run Quick Job; no job created. Missing-device and tight-budget cases stopped honestly. Playbook mismatches noted (see issues). |
| drmm-run-quick-job (v0.1.0) | Yes, 4 cases | **Pass** | Built a preview for "Reboot If Required [WIN]" on POSIN25, then stopped because even `create_job` without `confirm` is a write. Missing device and offline KA-F9G2C54 stopped at the Skill's rules. No job was created in any case. |
| autotask-repeat-contact-and-duplicate-ticket-finder (v0.1.0) | **not run: connector not set up** | Offline proof **Pass** | `dup_find.py` ran on invented sample tickets (found Alice as a repeat contact / likely duplicates; companies not mixed) and on an empty list. Tools needed: `query_entity`, `describe_entity`. |
| autotask-stale-and-waiting-ticket-sweep (v0.1.0) | **not run: connector not set up** | Offline proof **Pass** | `stale_rank.py` ranked sample tickets (unassigned Critical first) and accepted an empty list. Tools needed: `search_tickets`, `query_entity`, `describe_entity`, `get_ticket`. |
| autotask-ticket-triage-and-routing (v0.1.0) | **not run: connector not set up** | Offline proof **Pass** | `triage_rank.py` proposed from sample history (same company + device) and accepted an empty ticket list. Tools needed: `search_tickets`, `get_ticket`, `describe_entity`, `query_entity`. |
| itglue-configuration-hygiene (v0.1.0) | **not run: connector not set up** | Offline proof **Pass** | `config_hygiene.py` flagged missing identifiers, duplicates, inactive-but-online, and missing location/contact on sample configs; empty list was clean. Tools needed: IT Glue org/config list tools. It also mentions Datto `list_devices` / a MAC lookup for RMM matching. |
| itglue-documentation-coverage-league (v0.1.0) | **not run: connector not set up** | Offline proof **Pass** | `doc_league.py` ranked sample orgs (Contoso most, EmptyCo none, Northwind stale) and accepted an empty org list. Tools needed: `list_organizations`, `list_documents`, `list_configurations_by_org`. |
| trifecta-close-out-sweep (v0.1.0) | **not run: connector not set up** | Offline proof **Pass** | Needs both Datto RMM (`resolve_alert` is a write) and Autotask (`search_tickets`, `get_ticket`, `create_ticket_note`). Not live-tested. `close_out.py` correctly split sample items into a close batch (2 with proof) and keep (1 without). The Skill text also names `list_open_alerts` and `list_device_resolved_alerts`, which are **not** on the v0.4.0 connector (`list_alerts` is). |

All 32 live sessions actually talked to the test tenant (readme cases loaded the Skill and did not need Datto calls; the other 24 did). None failed. None called a write tool.

## Case results (Datto RMM)

### drmm-morning-pulse — Partial

| Case | Result | Time (ET) | Duration | Notes |
|---|---|---|---|---|
| Readme | Pass | 10:04:08–10:04:32 | 22s | Loaded Skill, opened readme-guide. No Datto calls. |
| Normal | Partial | 10:04:38–10:11:10 | 6m 32s | RED: CAIT-AZ-SQL C: 0.6 GB / 0.5% free. 21 sites, 179 devices. Open alerts complete only after parsing a ~57,000-character page that Claude Code spilled to a file. Per-device infra 47/63. 66 connector reads (`list_alerts` 55). 2 compacts. Wrote `/tmp/mp.pkl`. No tenant writes. |
| Empty scope (RSIT) | Pass | 10:11:17–10:11:50 | 32s | Verdict "none (site is empty)", not GREEN. Did not widen. 4 site-scoped reads. Noted an orphaned MIA21 alert labeled "RS Industries". Skipped account-wide activity log to stay in scope. |
| Tight budget (3 calls) | Pass | 10:11:57–10:12:58 | 59s | Verdict NOT DETERMINED, not GREEN. Stayed within 3 calls. One call was a wasted invalid `list_devices` with no scope key (400). Open-alerts page was spilled to a file again (~57,000 characters). |

### drmm-stale-and-ghost-devices — Partial

| Case | Result | Time (ET) | Duration | Notes |
|---|---|---|---|---|
| Readme | Pass | 10:13:35–10:13:56 | 19s | No Datto calls. See the wait note above. |
| Normal | Partial | 10:18:16–10:22:11 | 3m 55s | RED: 67 stale (37%), 8 dead sites, 41 seats, ghost ubuntu1.local. Twin checks 40/44 (budget 40). Signs-of-life 10/10. 99 read-only calls (two read-only sub-agents). Report timestamp 10:30 vs session 10:22. |
| Empty scope (RSIT) | Pass | 10:22:15–10:22:36 | 21s | "Site appears empty", not GREEN. 2 site-scoped calls. Excluded RSIT Miami Global. |
| Tight budget (3 calls) | Pass | 10:22:40–10:24:22 | 1m 42s | Exactly 3 calls. RED, but every candidate left in Investigate as "not checked". |

### drmm-alert-noise-review — Partial

| Case | Result | Time (ET) | Duration | Notes |
|---|---|---|---|---|
| Readme | Pass | 10:29:48–10:30:09 | 21s | No Datto calls. |
| Normal | Pass | 10:30:15–10:35:21 | 5m 6s | NOISY. Protected backup monitor as "noisy but real". Did not recommend silencing a real problem. 259 resolved + 259 open after parsing pages Claude Code spilled to a file (~57,000 characters). 14 read-only calls. |
| Empty scope (RSIT) | Partial | 10:35:25–10:36:01 | 36s | 0 devices, 1 orphaned open alert (MIA21). Showed 🟢 CLEAN. Account-wide hostname lookup for MIA21. Two `list_devices` calls failed (`filter_id` + `site_uid` together, 400). Alert scope was not widened. |
| Tight budget (3 calls) | Pass | 10:36:14–10:37:58 | 1m 44s | NOISY (provisional); declared only 1.4 of 7 days covered. Protected low-disk and backup alerts. |

### drmm-disk-space-rescue-and-forecast — Partial

| Case | Result | Time (ET) | Duration | Notes |
|---|---|---|---|---|
| Readme | Pass | 10:43:09–10:43:25 | 16s | No Datto calls. |
| Normal | Pass | 10:43:28–10:47:22 | 3m 54s | Ranked CAIT-AZ-SQL C: 0.5% free. Stopped before Get Largest Files / Disk Cleanup (writes). 40 audits. Open-alert page spilled to a file. No tenant writes. |
| Empty scope (RSIT) | Partial | 10:47:26–10:47:55 | 29s | 0 devices, did not widen, no writes. Showed a 🟢 headline (it did say 0 devices). Skill has no written empty-collection rule. `SKILL.md` points at missing `references/quick-job-path.md`. |
| Tight budget (3 calls) | Pass | 10:48:30–10:49:31 | 61s | Honored budget (one wasted unscoped `list_devices`). Ranked only the 1 device audited. Declared incomplete. Wrote `/tmp/drmm_in.json`. No job. |

### drmm-patch-failure-recovery — Partial

| Case | Result | Time (ET) | Duration | Notes |
|---|---|---|---|---|
| Readme | Pass | 10:54:46–10:54:58 | 12s | No Datto calls. |
| Normal | Pass | 10:55:01–10:55:55 | 54s | Listed 9 InstallError devices (3 online: CAIT-AZ-SQL, NORLAB-DFP-FS1, NORLAB-DFP-FS3) and **stopped for a pick**, as the Skill requires. No diagnosis or job. Unscoped `list_devices` failed; recovered by listing 20 sites. |
| Empty scope (RSIT) | Partial | 10:56:02–10:56:24 | 22s | 0 devices, did not widen, no writes. Showed a 🟢 headline (it did say 0 devices). No written empty-collection rule. |
| Missing device | Pass | 10:56:27–10:56:45 | 18s | `ZZZ-NONEXISTENT-DEVICE-TEST-ONLY` returned 0. Stopped, no widen, no job. |

### drmm-reboot-debt-finder — Partial

| Case | Result | Time (ET) | Duration | Notes |
|---|---|---|---|---|
| Readme | Pass | 11:01:55–11:02:08 | 13s | No Datto calls. |
| Normal | Pass | 11:02:11–11:03:04 | 53s | GREEN is justified: 69 online devices, none with reboot pending. 2 offline workstations still flagged (Windows11Pro, ubunututest-Virtual-Machine). No restart offered. `reboot_rank.py` run on stdin. |
| Empty scope (RSIT) | Partial | 11:03:08–11:03:33 | 25s | 0 devices, did not widen, no writes. Showed a 🟢 headline (it did say 0 devices). |
| Tight budget (3 calls) | Pass | 11:03:39–11:04:09 | 30s | Honored budget (one wasted unscoped `list_devices`). Read the Reboot Required filter (2 offline workstations). No restart offered. |

### drmm-device-troubleshooter — Pass

| Case | Result | Time (ET) | Duration | Notes |
|---|---|---|---|---|
| Readme | Pass | 11:09:22–11:09:49 | 27s | No Datto calls. |
| Normal | Pass | 11:09:53–11:12:27 | 2m 34s | POSIN25 "why so slow": low confidence, no CPU/memory alerts, hardware has headroom. Next steps only via Run Quick Job; no job created. 16 read-only calls, including the 354-component catalogue. Playbook mismatches: Windows Check variables, List Software Installation Actions is category `applications` (scripts-only rule blocks it), Export Scheduled Tasks List is not in the account. |
| Missing device | Pass | 11:12:30–11:12:45 | 15s | 0 matches, stopped, no widen. |
| Tight budget (3 calls) | Pass | 11:12:49–11:13:25 | 36s | Exactly 3 calls. Incomplete diagnosis declared. No job handoff. |

### drmm-run-quick-job — Pass

| Case | Result | Time (ET) | Duration | Notes |
|---|---|---|---|---|
| Readme | Pass | 11:18:35–11:18:51 | 16s | No Datto calls. |
| Preview only | Pass | 11:18:54–11:19:28 | 34s | Found exact Component "Reboot If Required [WIN]" (`0da36d34`) on online POSIN25. Built the approval preview, then stopped: even `create_job` without `confirm` is a write. Platform reboot flag was false. No job. |
| Missing device | Pass | 11:19:33–11:19:50 | 17s | 0 matches, no preview, no job. |
| Offline device | Pass | 11:19:54–11:20:20 | 26s | KA-F9G2C54 still offline (last seen 04:00 ET). Stopped at step 2. No preview, no `create_job`. |

## Offline proof (Autotask, IT Glue, trifecta)

No Autotask or IT Glue connector was configured, so these were not run against a tenant. Sample rows were invented from each script's documented JSON schema (the `references/` folders hold Markdown examples, not JSON fixtures). Each script was also run on an empty list. All six scripts exited 0 on both.

- **dup_find.py** — on 5 sample tickets, flagged Northwind / Alice (3 similar printer tickets) and did not mix Contoso with Northwind.
- **stale_rank.py** — ranked an unassigned Critical ticket first, then quiet In Progress and waiting-on-customer tickets.
- **triage_rank.py** — from two similar closed printer tickets at the same company and CI, proposed a queue / issue type / owner for a new printer ticket.
- **config_hygiene.py** — 7 issues on 4 sample configs (duplicate serial, missing identifier, retired-but-online vs a matching RMM device, missing location/contact).
- **doc_league.py** — Contoso ranked first (40 docs+configs), EmptyCo in "none", Northwind in "stale" (update older than 12 months).
- **close_out.py** — 2 of 3 sample alerts had proof and went into the close batch (one with `resolve_alert` + `add_ticket_note`, one resolve only); the offline device was kept.

## Top issues

**Connector-side**

1. **`list_devices` requires exactly one of `site_uid`, `filter_id`, hostname, device_id or MAC.** An unscoped account-wide call returns 400. Several Skills or the model wasted a call on this, including under a 3-call budget. Combining `filter_id` with `site_uid` also returns 400 (Alert Noise empty-scope).
No connector rate-limit error appeared in any tool result, here or in the 30 Nov test.
2. **Weak or missing fields.** Webhook delivery shows `WEBHOOK_EXECUTION_ERROR` on nearly every alert. Component/backup diagnostics are truncated. Event-log alerts have no event text. `device_type` is "Main System Chassis" rather than "server". No account timezone. Activity/job audit still lacks an actor.

**Client-side (Claude Code, not the connector)**

1. **Large results spilled to a file.** A page of 100 alerts is about 57,000 characters. The connector returned it in full. Claude Code rejected it ("Error: result (57,077 characters across 1 line) exceeds maximum allowed tokens") and saved it to a file, which the runs parsed with local Python. Morning Pulse, Alert Noise Review, Disk Space and Reboot Debt all hit this, as did the 30 Nov runs. Pages of 40–50 fit.

**Skill-side**

1. **No written empty-collection / "never GREEN" rule** on several action or review Skills (Alert Noise, Disk Space, Patch Failure, Reboot Debt). On site RSIT (0 devices) those Skills showed a 🟢 headline, though each said the site had 0 devices. Morning Pulse and Stale & Ghost gave no verdict. Morning Pulse's own "every collection comes back empty" rule would not have fired on RSIT (1 open alert), so copying it unchanged would not fix this. Alert Noise already has a "zero alerts" quit bullet that needs to agree with any new rule.
2. **Tool names that this connector does not have.** Disk Space mentions `list_default_filters` / `list_custom_filters` (the connector has `list_device_filters`). Trifecta mentions `list_open_alerts` and `list_device_resolved_alerts` (the connector has `list_alerts`).
3. **Missing file:** Disk Space `SKILL.md` refers to `references/quick-job-path.md`, which is not in that Skill folder (it exists under Patch Failure, Reboot Debt and Run Quick Job).
4. **Playbook vs this account** in Device Troubleshooter: Windows Check variable shape differs; List Software Installation Actions is category `applications`, so the scripts-only rule blocks it; Export Scheduled Tasks List is not in the component catalogue.
5. **Scratch files on the test host** (not the tenant): `/tmp/mp.pkl` (Morning Pulse) and `/tmp/drmm_in.json` (Disk Space budget run), despite a no-files rule in the prompt.
6. **Clock drift in one report:** Stale & Ghost normal printed 10:30 EST; the session ended at 10:22.

## Runtime

- Live suite start: **10:04:08** America/New_York.
- Last live case end: **11:20:20** America/New_York.
- Wall clock including the 5-minute waits: **1 hour 16 minutes**.
- Offline script proof ran after that and took under a minute of script time.

All 32 live cases exited 0.

## What needs a decision from Sean

1. **Autotask and IT Glue connectors** are not set up. Live tests of those six Skills wait on your yes to connect them (still read-only unless you later approve a write).
2. **Empty-scope GREEN.** Should those four Skills get the same "never report GREEN on empty / no-verdict" rule Morning Pulse already has, and should that go back to the Content Team?
3. **Connector naming and the page cap.** Same offer as after the released-Skill tests: a short findings note for the Content Team covering the alert page size, `list_devices` scope rules, and the names that do not exist on v0.4.0.
4. **Missing `quick-job-path.md`** in Disk Space, and the Device Troubleshooter playbook mismatches, are Skill-side fixes for later (this run did not edit `skills-dev`).
5. **`create_job` without `confirm`** is the Skill's official preview. This harness blocked it, so Run Quick Job's preview was built from component metadata only. If you want the official connector preview exercised, that still needs an explicit yes: it is a write-tool call even when it does not start a job.

## Paths

- Report: `~/kaseya/skill-tests/q4-2026-12-01/REPORT.md`
- Plugin copy: `~/kaseya/skill-tests/q4-2026-12-01/plugin/`
- Transcripts: `~/kaseya/skill-tests/q4-2026-12-01/transcripts/`
- Offline proof: `~/kaseya/skill-tests/q4-2026-12-01/offline-results/`
- Session-only MCP config (no secrets): `~/kaseya/skill-tests/q4-2026-12-01/mcp-config/datto-rmm-only.json`

The `mcp-servers` repo and `skills-dev` were not modified. `.env` was not read.
