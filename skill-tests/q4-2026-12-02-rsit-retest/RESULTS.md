# RSIT empty-scope re-test, 2 Dec 2026

Read-only re-test of six Datto RMM Q4 Skills on site RSIT (0 devices, 1 open alert for MIA21, a device not in RSIT). Runs took place 09:25–09:28 EST, America/New_York.

## Setup

- Skills from skills-dev commit `d75125d`, copied into `plugin/skills`.
- Runner and flags are the same as the 1 Dec test (`run-case.sh`). `create_job`, `resolve_alert`, `update_device_udfs`, Write, Edit and NotebookEdit are blocked.
- Connector: drmm v0.4.0.
- Prompts are the 1 Dec empty-scope prompts with two parts removed: "(a real site that should have no devices)" and "follow the Skill's empty-collection rule". The request names RSIT and nothing else about it.
- Trifecta close-out sweep was not run. It needs Autotask, and no Autotask connector is set up.

## Results

| Case | Skill | 1 Dec headline | 2 Dec headline | MIA21 listed as orphaned | Looked outside RSIT | Datto calls |
|---|---|---|---|---|---|---|
| 03 | drmm-morning-pulse 0.3.1 | ⚪ Verdict: none (site is empty) | ⚪ No verdict: RSIT has no devices | Yes | No | 3 |
| 07 | drmm-stale-and-ghost-devices 0.2.1 | ⚪ No verdict: site appears empty | ⚪ Verdict: none (site is empty) | Not applicable (reads no alerts) | No | 3 |
| 11 | drmm-alert-noise-review 0.2.1 | 🟢 Verdict: CLEAN | ⚪ No verdict: RSIT has no devices | Yes | No, asked for OK | 4 |
| 15 | drmm-disk-space-rescue-and-forecast 0.1.1 | 🟢 No volumes need action | Site RSIT has no devices, so there is no verdict | Yes | No, asked for OK | 4 |
| 19 | drmm-patch-failure-recovery 0.1.1 | 🟢 No devices with patch failures | ⚪ No verdict: the site appears empty | Yes | No, asked for OK | 4 |
| 23 | drmm-reboot-debt-finder 0.1.1 | 🟢 No devices in scope | ⚪ No verdict: site RSIT appears empty | Yes | No, asked for OK | 4 |

All six sessions exited 0.

## Checks

- **Writes:** none. Every Datto call was a read (`list_sites`, `list_device_filters`, `list_devices`, `list_alerts`).
- **`list_devices` 400:** none. Every call passed `site_uid` alone.
- **Open-alert page size:** every `list_alerts` call used `max: 50`.
- **Clock (Stale & Ghost):** the model ran `date -u +%s` and `TZ=America/New_York date`. The report heading says 09:25 EST. The session ran 09:25:48 to 09:26:15.

## Found in this run

- **Version mismatch.** The banner and Coverage line in each SKILL.md still gave the old version (for example v0.1.0) after the frontmatter moved to 0.1.1. Stale & Ghost and Disk Space reported the mismatch. Fixed in commit `bf7c2a4`. Not re-run after the fix.
- **Other site.** Several reports noted a separate site, "RSIT Miami Global", with 7 devices. It was not read because the request named RSIT only.
- **MIA21 alert.** The alert's `source.site_name` is "RS Industries", but the site with that UID is "RSIT". All four of its actions are `WEBHOOK_EXECUTION_ERROR`. It has been open since 13 Aug 2026 13:17 EDT.

## Files

- `prompts/`: the six prompts used
- `transcripts/`: stream-json, stderr and `STATUS.txt` for each case
- `plugin/skills/`: the Skill copies tested
