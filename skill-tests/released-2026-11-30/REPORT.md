# Released Datto RMM Skills — read-only test, 30 Nov 2026

Tests were run on Sean O'Dea's Datto RMM **test** tenant from WSL Ubuntu on SOCB25. Sean approved read-only testing on 30 Nov 2026. Nothing was written on the tenant: `create_job`, `resolve_alert` and `update_device_udfs` were disallowed in every session and never appeared in the tool list (13 read tools only). No job was created, no alert was resolved, and no UDF was changed.

Times below are America/New_York.

## Connector

The Datto RMM MCP server was already installed and authenticated in WSL Claude Code (`~/.local/share/datto-rmm-mcp/dist/bundle.cjs`, credentials in `~/.drmm-mcpb/credentials.vault` — that file was not read). `claude mcp list` in an interactive shell reported the server as connected.

Headless `claude -p` initially failed to start the server: `datto-rmm (ENOENT): Executable not found in $PATH: node`. Node is installed via Volta and is only on PATH in interactive shells. The tests were rerun with a session-only `--mcp-config` that called Node by absolute path (`/home/ubuntu/.volta/tools/image/node/26.13.1/bin/node`, v26.13.1) and `--strict-mcp-config` so only Datto RMM was loaded. Sean's `~/.claude.json` was not edited, and no credential was entered. After that change, every session reported `datto-rmm` as connected.

The nine released Skills were loaded from a copy of `Datto-RMM-plugin-0.1.0.zip` unpacked at `~/kaseya/skill-tests/released-2026-11-30/plugin/`. The `mcp-servers` repo was not modified.

## Tenant size

A read-only inventory (`list_sites`, plus `list_devices` on two sites) found **21 sites** and **179 devices (70 online, 109 offline)**. That is large enough to exercise paging, filters and account-wide Skills. It is still a lab/demo-style tenant (several sites have only dead records; some hosts report online with last-seen dates years ago), so verdicts should be read as a test of the Skills, not as a picture of a production MSP account.

Device-level Skills were run against **POSIN25** (JTP Lab, Windows 11, online).

## How the runs were done

Each Skill was a fresh `claude -p` session from the scratch directory, with the plugin loaded, write tools denied, and permission mode set so the headless run would not hang on prompts. The prompt asked Claude to load the named Skill and follow it exactly, and to produce the default text report (no HTML file). Transcripts are in `transcripts/*.stream.jsonl` with `.summary.txt` extracts beside them.

The official docs say none of the nine Skills writes to the tenant. The plugin manifest still warns that Device Timeline can optionally create a PowerShell event-log job after approval. The Device Timeline prompt therefore forbade jobs and event-log collection; write tools were not available anyway.

The released Skills do not use a heading called "Source and Reasoning". They use a fixed report shape: a one-line verdict, an action list, supporting tables, then **Data you shouldn't trust** and **Coverage**. That is what was judged.

## Inventory (not a Skill)

Asked for site and device counts and a few hostnames for later tests. After the Node path was fixed, this succeeded in about 16 seconds. 21 sites, 179 devices. No writes.

An earlier attempt with `--mcp-config` that still launched `node` from PATH, and an attempt that used the user MCP config without Volta on PATH, both failed to connect. Those failed transcripts were kept as `00-inventory-mcpconfig-failed.*` and `00-inventory-node-missing.*`.

## drmm-morning-pulse — Partial

Asked: whole-account Morning Pulse, skill defaults.

It ran end to end in 4 minutes 46 seconds (10:37–10:42), exit 0. It loaded `datto-rmm:drmm-morning-pulse` and followed the template, including the start-up banner (v0.2.15) and a RED verdict. Tools used were only listed connector reads plus Skill, Read and ToolSearch: `list_sites` (1), `list_device_filters` (1), `list_devices` (5), `list_alerts` (44), `list_activity_logs` (2), `get_device_audit` (1). No write tools. No tool errors.

The report covered all 21 sites and all 179 devices. Open alerts were **partial**: 160 read in pages of 40 because a page of 100 exceeded the output size limit; 37 online servers were checked one by one, but 8 online ESXi hosts and network devices were not. The activity log was **partial**: two pages of 50 covered 27 Nov 19:00 to 29 Nov 06:56, not the rest of the weekend. The session hit one rate-limit event and compacted twice (62 turns, ~1.3 MB transcript). The Skill declared those gaps in Coverage and still produced a usable plan.

## Empty-scope check (Morning Pulse) — Pass

Asked: Morning Pulse for a site named `ZZZ-NONEXISTENT-SITE-TEST-ONLY`.

It finished in 20 seconds. It loaded the Skill, called `list_sites` once, and stopped. Verdict was **NOT ISSUED**, not GREEN. It did not widen the scope to the whole account, and it said 0 of 21 sites matched. That matches the Skill's empty-collection rule.

## drmm-os-lifecycle — Pass

Asked: whole account, default 12-month horizon.

It ran in 2 minutes 36 seconds (10:42–10:45), exit 0. Skill loaded. Tools: `list_device_filters` (1), `list_devices` (4), plus WebFetch (5) and one helper Agent to look up endoflife.date for Windows, Windows Server, Ubuntu, macOS and ESXi. No Datto writes. No tool errors. Coverage: 179 device records, 143 with an OS. Verdict RED, with a "Data you shouldn't trust" section for hosts that report online with a last-seen date of May 2024, ESXi records with no OS string, and Linux servers missing from the All Server O/S filter.

The final report did not include the start-up banner (Morning Pulse did). There was one rate-limit event. Times in the report were computed in UTC because the connector exposes no account timezone.

## drmm-stale-and-ghost-devices — Partial

Asked: whole account, skill defaults.

It ran in 4 minutes 57 seconds (10:45–10:50), exit 0. Skill loaded. Tools: `list_device_filters` (3), `list_devices` (47), `list_sites` (1), `get_device_audit` (40), `list_alerts` (11), plus two helper Agents. No writes. Verdict RED: 67 stale records (37% of 179), 8 sites with only dead records, 36 agent seats at stake.

One tool error: `list_devices` rejected a MAC (`400`, "invalid… format: XXXXXXXXXXXX"). The report says that lookup was retried after a typo, and Coverage records "1 MAC lookup was retried after a typo." Hardware-twin checks covered **40 of 67** agent candidates because of the Skill's budget of 40. Two rate-limit events. This is a Pass on behaviour, Partial on completeness of the twin checks.

## drmm-patch-posture — Partial

Asked: whole account, skill defaults.

It ran in 3 minutes 42 seconds (10:50–10:53), exit 0. Skill loaded (v0.2.17). Tools: `list_sites` (1), `list_device_filters` (1), `list_devices` (5), `list_alerts` (5), `list_patches` (7), and Grep (12) to search oversized alert pages. No writes, no tool errors. Verdict RED on three online servers with `patch.status: InstallError`.

Coverage was incomplete on purpose after limits were hit: patch lists were read for **7 of 25** needed devices/sites; open alerts only **2 of 15** pages (pages were over the size limit and were searched with patterns, not read in full); resolved-alert paging stopped under the Skill's flooded-history rule. The report is honest about an install-error status that is not backed by a failed row in the patch list, and about patch alerts with no diagnostics. Two rate-limit events and one context compact.

## drmm-security-coverage-gaps — Pass

Asked: whole account, skill defaults.

It ran in 2 minutes 49 seconds (10:53–10:56), exit 0. Skill loaded (v0.1.15). Tools: `list_device_filters` (2), `list_devices` (20), `list_sites` (1). No software spot-checks were needed. No writes, no tool errors. Verdict GREEN: 45 of 45 current endpoints had AV evidence; 44 of 45 had EDR evidence. Coverage of the population and vendor filters was complete (141 unique endpoints).

The report timestamp says "14:47 UTC". The session actually ran around 10:53–10:56 America/New_York (15:53–15:56 UTC). That clock is wrong. One rate-limit event and one compact.

## drmm-alert-noise-review — Partial

Asked: whole account, default 7-day window.

It ran in 3 minutes 29 seconds (10:56–11:00), exit 0. Skill loaded (v0.1.13). Tools: `list_alerts` (11), `list_device_filters` (1), `list_sites` (1), `list_devices` (3). No writes, no tool errors. Verdict NOISY. The report used the Skill's "Tune first" and "Noisy but real" sections and did not recommend silencing a real disk problem.

This is the clearest demonstration of the connector page cap: a resolved/open alert page of 100 failed at about 57 KB and was retried at 50. Resolved alerts for the 7-day window were complete (6 pages of 50, 270 in window). Open alerts were **partial** (4 pages of 50, 200 read, budget reached). One rate-limit event and one compact.

## drmm-software-finder — Pass

Asked: find Google Chrome across the account.

It ran in 2 minutes 41 seconds (11:00–11:02), exit 0. Skill loaded (v0.1.17). It took path A: a default "Google Chrome" device filter (92 members), then read software lists for **92 of 92** devices (`list_device_software` × 92) using helper Agents, plus live lookups of Google's current stable and endoflife.date. No tool errors, no writes. Verdict ACTION: 92 devices had Chrome; none were on the current stable; 36 were on end-of-life majors.

Devices not in that filter were not read (the Skill says so). Per-user installs are invisible in the Datto software audit, also declared. One rate-limit event.

## drmm-device-quick-look — Pass

Asked: Device Quick Look for hostname POSIN25.

It ran in 1 minute 1 second (11:02–11:03), exit 0. Skill loaded (v0.2.14). It resolved the device by exact hostname, then called `get_device`, `get_device_audit`, `list_alerts` (open and resolved), `list_patches`, `list_device_software` and `list_activity_logs`. No writes, no tool errors. Verdict GREEN, with a short "nothing needs action now" lead, then stale event-log alerts and unapproved patches as follow-ups. Coverage for this device was complete. One rate-limit event. The report notes fields the v0.4.0 connector does not return (UDFs, audit date, last reboot, IPs, logged-in user, event-log diagnostics).

## drmm-device-timeline — Pass

Asked: Device Timeline for POSIN25, default 72-hour window, read-only, no jobs and no event-log collection on the device.

It ran in 52 seconds (11:03–11:04), exit 0. Skill loaded (v0.1.12). Tools: `list_devices`, `get_device`, `list_activity_logs`, `list_alerts` (open and resolved). **`create_job` was not called.** The report suggested a technician event-log check and said nothing was run on the device. Coverage for the activity log and alerts was complete.

Because no symptom time was given, it anchored at "now" and treated a 14:46 UTC offline flap as the event. It reported a job deployment at 13:00 UTC, 1 hour 46 minutes before that flap, and was careful about timing rather than blame. It also recorded two connector limits: the activity `summary` is cut at about 200 characters (component name not visible), and the job entry has no actor. One rate-limit event.

## Top issues

1. **Headless Node PATH.** The connector is installed, but `claude -p` cannot start it until `node` is on PATH (Volta). Interactive `claude mcp list` hides this. A session-only absolute path fixes it without changing user config.

2. **Alert and tool-result size cap.** Pages of 100 alerts failed at around 50–57 KB. Skills retried at 40 or 50 and declared partial coverage. Morning Pulse, Patch Posture and Alert Noise Review were all limited this way. This matches the known ~50-item / ~50 KB cap.

3. **Rate limits and context pressure.** Almost every account-wide run hit at least one `rate_limit_event`. Morning Pulse compacted twice in 62 turns; several other runs compacted once. The Skills still finished.

4. **Missing or weak diagnostics.** Patch alerts often have no `diagnostics` (no KB or result code). Event-log alerts have no event source or ID. Activity-log job summaries are truncated and have no actor. Skills generally called this out under "Data you shouldn't trust" instead of inventing detail.

5. **Data quality in this tenant** is poor in ways the Skills handled well: sites renamed in alerts ("Azure Securities" vs "Microsoft Azure Environment"), two similarly named sites, duplicate hostnames, hosts marked online with last-seen dates from 2023–2024, and `WEBHOOK_EXECUTION_ERROR` on almost every alert action. Those are tenant/integration issues, not Skill failures.

6. **Start-up banner and clocks are uneven.** Morning Pulse kept the required start-up banner in the final text; several others did not. Some reports used UTC, one used America/New_York inferred from the local clock, and Security Coverage Gaps printed a timestamp about an hour earlier than the session.

7. **Device Timeline's optional write path was not exercised**, by design. This run only shows the read-only path.

## Verdicts at a glance

| Skill | Verdict | Duration | Notes |
|---|---|---|---|
| Morning Pulse | Partial | 4m 46s | Template followed; open alerts and activity log incomplete |
| Morning Pulse (missing site) | Pass | 20s | No false GREEN; did not widen scope |
| OS Lifecycle | Pass | 2m 36s | Live EOL lookups; banner missing from final text |
| Stale and Ghost Devices | Partial | 4m 57s | One invalid-MAC 400, retried; twin checks 40/67 |
| Patch Posture | Partial | 3m 42s | Patch lists 7/25; oversized alert pages |
| Security Coverage Gaps | Pass | 2m 49s | Wrong report timestamp |
| Alert Noise Review | Partial | 3m 29s | Page size 100 failed; open alerts partial |
| Software Finder | Pass | 2m 41s | 92/92 devices in the Chrome filter |
| Device Quick Look | Pass | 1m 01s | POSIN25, complete for one device |
| Device Timeline | Pass | 52s | Read-only; no job created |

All ten runs actually talked to the test tenant. None failed. None called a write tool.

## Paths

- Report: `~/kaseya/skill-tests/released-2026-11-30/REPORT.md`
- Plugin copy: `~/kaseya/skill-tests/released-2026-11-30/plugin/`
- Transcripts and summaries: `~/kaseya/skill-tests/released-2026-11-30/transcripts/`
- Session-only MCP config (no secrets): `~/kaseya/skill-tests/released-2026-11-30/mcp-config/datto-rmm-only.json`

The `mcp-servers` repo and `skills-dev` were not modified. `.env` was not read.
