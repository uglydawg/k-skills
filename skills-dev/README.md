# Skills in development (very early alpha, version 0.1.0)

## 23 Nov 2026: all 49 named Skills drafted

- **Q1 2027 Phase 1 (17)** and **Phase 2 (18)**, generated from `_tools/specs_q1_phase1.py` and `_tools/specs_q1_phase2.py` with `python3 _tools/skillgen.py specs_q1_phase1` (or `phase2`). Edit the spec and regenerate.
- **One shared counting script**, `_shared/scripts/tally.py` (tested on sample rows), copied into each Q1 Skill's `scripts/`, with a rules file per Skill in `references/` (`rules.json`, or one file per entity). It counts a missing value as unknown, never as zero, can add up one field (`sum`), and takes `--set name=value` with defaults from the rules file. All 39 rules files ran on generated sample rows. Of these, the six Autotask ones also ran on live rows (13 Dec 2026).
- **Autotask Q1 drafts, v0.3.0 (14 Dec 2026).** The six were rewritten to the tools the public Autotask connector lists (v0.2.0). On 14 Dec an assistant ran them and the three newer Autotask Skills from start to finish on a demo tenant; v0.3.0 (v0.2.0 for the three) fixes what that showed. `_shared/scripts/autotask_rows.py` turns the raw rows into the rows `tally.py` counts; it is copied into the six Skills. Tests: `tests/test_autotask_rows.py`.
- **Tool status** in every Q1 draft: what it needs, whether that tool exists today, and what the Skill does until it does. No draft calls a tool the connector does not list.
- **Fix Skills hand runs over.** The Q1 Fix Skills never call `create_job`: each fix is a run request for `drmm-run-quick-job` (`references/run-request.md`). Ticket writes go through `autotask-guarded-changes`. The Q4 Fix Skills Disk Space Rescue, Patch Failure Recovery and Reboot Debt Finder do the same since v0.2.0 (8 Dec 2026).
- **Jira:** `jira/` (build with `python3 _tools/build_jira.py` from the v2 drafts in Downloads): Initiative and three Epics v3, task cards per Epic, and `50-Skills-Tasks.csv` (50 Tasks, Parent = Epic key). The v2 drafts are no longer in Downloads, so the Q4-DR-6 backfill of 9 Dec was edited into `jira/` by hand.
- **To check:** Password Hygiene Report (Q1B-IT-1) reads metadata only, but the 29 Oct roadmap rule said no password Skills; Client Environment Review overlaps the installed `itglue-organization-overview` and `itglue-environment-review`.

Kaseya Automation Content Team · drafted 29 Oct 2026 · live test status per Skill is in the checklist (`python3 _tools/checklist.py`).

**Sorted by product on disk:** `drmm/` (27), `autotask/` (12), `itglue/` (7), `trifecta/` (16, Skills that use all three products). The release is in each spec (`quarter`) and in the tables below, not in the folder name: Q4 2026 has 27 (15 from the Jira Epic plus 12 additions of 9, 10 and 13 Dec), Q1 2027 Phase 1 has 17, Phase 2 has 18. Versions are in each SKILL.md and in git history, not in file or folder names. All 50 Skills of the Initiative are drafted (49 on 23 Nov 2026, the fiftieth on 9 Dec 2026). `jira/` holds the Initiative, the three Epics (version 3) and one Task per Skill. A new Skill goes in the folder of its name prefix (`drmm-`, `autotask-`, `itglue-`, `trifecta-`); the generator picks it from the name. `_shared/` and `_tools/` stay at the top. The Q4 Skills follow the Jira Epic RMM-31255 (v2, 18 Nov 2026).

| Skill | Quarter | Acts? | Script | Hand-written or generated |
|---|---|---|---|---|
| `_shared/quick-job-path.md` | shared | the shared six-step path | — | hand-written |
| `drmm/drmm-run-quick-job` | Q4 2026 (Q4-DR-4) | Quick Job, one device (the one place that acts) | — | hand-written, 18 Nov |
| `drmm/drmm-device-troubleshooter` | Q4 2026 (Q4-DR-5) | read and diagnose; hands every step to Run Quick Job | — | v0.3.0 from the installed v0.2.1, 18 Nov |
| `drmm/drmm-account-change-and-activity-audit` | Q4 2026 (Q4-DR-6) | read only | `activity_audit.py` | generated, `_tools/spec_audit.py`, 9 Dec |
| `drmm/drmm-morning-pulse` | Q4 2026 (Q4-DR-7) | read only; hands fixes to Troubleshooter | — | v0.3.0 from the installed v0.2.15, new layout 18 Nov |
| `drmm/drmm-alert-noise-review` | Q4 2026 (Q4-DR-8) | read only; hands fixes to Troubleshooter | — | v0.2.0 from the installed v0.1.13, new layout 18 Nov |
| `drmm/drmm-stale-and-ghost-devices` | Q4 2026 (Q4-DR-9) | read only; never removes records | — | v0.2.0 from the installed v0.1.13, new layout 18 Nov |
| `drmm/drmm-disk-space-rescue-and-forecast` | Q4 2026 | reads; hands every fix to Run Quick Job | `disk_rank.py` | hand-written |
| `drmm/drmm-reboot-debt-finder` | Q4 2026 | reads; hands every restart to Run Quick Job | `reboot_rank.py` | hand-written |
| `drmm/drmm-patch-failure-recovery` | Q4 2026 | reads; hands every fix to Run Quick Job | `patch_cause.py` | hand-written |
| `itglue/itglue-documentation-coverage-league` | Q4 2026 | read only | `doc_league.py` | generated |
| `itglue/itglue-configuration-hygiene` | Q4 2026 | read only | `config_hygiene.py` | generated |
| `trifecta/trifecta-close-out-sweep` | Q4 2026 | gated API batch (resolve alert, ticket note) | `close_out.py` | generated |
| `autotask/autotask-ticket-triage-and-routing` | Q4 2026 | read only; proposals go to `autotask-guarded-changes` | `triage_rank.py` | generated (`_tools/spec_triage.py`) |
| `autotask/autotask-stale-and-waiting-ticket-sweep` | Q4 2026 | read only; drafts nudges for a technician to post | `stale_rank.py` | generated (`_tools/spec_stale.py`) |
| `autotask/autotask-repeat-contact-and-duplicate-ticket-finder` | Q4 2026 | read only; proposes merges | `dup_find.py` | generated (`_tools/spec_dup.py`) |



To change a generated Skill, edit its spec in `_tools/` and run `python3 _tools/skillgen.py spec_<name>`. The generator overwrites SKILL.md and `references/` (not `scripts/`). The hand-written three are edited directly.

**Q4 2026 against the Jira Epic RMM-31255 (v2, 18 Nov 2026).** All 15 are drafted. Q4-DR-6 Print Spooler Reset was folded into the Device Troubleshooter's printing playbook on 18 Nov 2026. On 9 Dec 2026 the slot was backfilled with Account Change and Activity Audit (Find, keeps the ID Q4-DR-6), so Q4 is 15 Skills and the Initiative has 50 named Skills. The 12 Q4 additions below do not count toward the 50. Q4-DR-7, DR-8 and DR-9 started as copies of the installed Skills (Oct 2026) and were moved to the new layout on 18 Nov 2026: scope statement, Start with, Ask next, hand-over rules, and hand-offs to the Troubleshooter and Run Quick Job. Findings and rules are unchanged. Edits here do not change the installed copies.

**Q4 additions (9 Dec 2026).** The six Datto RMM drafts of 29 Oct went to `backlog/` on 18 Nov because they do not match the Jira names and are not in Epic RMM-31255. On 9 Dec they moved back to Q4 as additions outside the Epic, with specs set to `quarter="q4-2026"`, version 0.2.0, the Fix Skills switched to Run Quick Job hand-offs, and one read-only live run each (reports not kept in the repo). Jira is not updated. Two overlap Q1 Phase 1: Job and Automation Run Review with Device Job History Review (Q1A-DR-5), and EDR and Defender Health with Security Agent Recovery (Q1A-DR-8).

| Skill | Jira | Acts? | Script | Hand-written or generated |
|---|---|---|---|---|
| `drmm/drmm-rogue-and-competing-tool-cleanup` | not in Epic | reads; hands every removal to Run Quick Job | `tool_classify.py` | generated (`_tools/spec_rogue.py`) |
| `drmm/drmm-edr-and-defender-health` | not in Epic | reads; hands every fix to Run Quick Job | `av_health.py` | generated (`_tools/spec_edr.py`) |
| `drmm/drmm-agent-coverage-and-health` | not in Epic | reads; hands every check to Run Quick Job | `agent_versions.py` | generated (`_tools/spec_agent.py`) |
| `drmm/drmm-job-and-automation-run-review` | not in Epic | read only | `job_review.py` | generated (`_tools/spec_jobs.py`) |
| `drmm/drmm-shadow-ai-inventory` | not in Epic | read only | `ai_match.py` + `catalogue.json` | generated (`_tools/spec_ai.py`) |
| `drmm/drmm-windows-10-exit-planner` | not in Epic | read only | `win10_exit.py` | generated (`_tools/spec_win10.py`) |
| `drmm/drmm-alert-to-psa-delivery-health` | not in Epic (10 Dec) | read only | `alert_delivery.py` | generated (`_tools/spec_alertdelivery.py`) |
| `drmm/drmm-site-to-autotask-mapping-check` | not in Epic (10 Dec) | read only | `site_mapping.py` | generated (`_tools/spec_sitemap.py`) |
| `drmm/drmm-backup-coverage-and-failure-review` | not in Epic (10 Dec) | read only | `backup_coverage.py` | generated (`_tools/spec_backup.py`) |
| `autotask/autotask-timesheet-gap-check` | not in Epic (13 Dec) | read only | `timesheet_gaps.py` | generated (`_tools/specs_autotask_dec.py`) |
| `autotask/autotask-recurring-service-margin-check` | not in Epic (13 Dec) | read only | `service_margin.py` | generated (`_tools/specs_autotask_dec.py`) |
| `autotask/autotask-technician-workload-balance` | not in Epic (13 Dec) | read only | `workload.py` | generated (`_tools/specs_autotask_dec.py`) |

The three Autotask Skills were added on 13 Dec 2026. Their reads and scripts ran read only on a demo tenant; no assistant has run the whole Skill yet. That tenant had no service below cost and no open ticket with an owner, so those paths have run on made-up rows only.

The three Datto RMM Skills before them were added on 10 Dec 2026 from a gap check of the Datto RMM API against the Skills. Each was run on 10 Dec with the Skill's own tool calls on the test tenant (219 open and 100 resolved alerts; 21 sites and 10 `get_site`; one site of 36 devices and the `All Server O/S` filter of 84 servers). The runs added `Datto Cloud Continuity` to the backup agents, current site names to the alert Skill, and the account-wide alert read for a filter scope.

Two Jira Q4 Skills replaced earlier proposals: Q4-DR-4 Stopped Service Recovery and Q4-DR-5 Agent Check-in Repair became Run Quick Job and Device Troubleshooter. Stopped services and agent check-in are playbooks in the Troubleshooter (`references/playbooks.md`). Each script was run once on invented sample data. That is not a test against real API output: field names in the inputs are the Skill's own normalised names and must be checked against the connector on the first live run.
