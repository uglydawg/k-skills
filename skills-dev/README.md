# Skills in development (very early alpha, version 0.1.0)

## 23 Nov 2026: all 49 named Skills drafted

- **Q1 2027 Phase 1 (17)** in `q1-2027-phase-1/` and **Phase 2 (18)** in `q1-2027-phase-2/`, generated from `_tools/specs_q1_phase1.py` and `_tools/specs_q1_phase2.py` with `python3 _tools/skillgen.py specs_q1_phase1` (or `phase2`). Edit the spec and regenerate.
- **One shared counting script**, `_shared/scripts/tally.py` (tested on sample rows), copied into each Q1 Skill's `scripts/`, with a rules file per Skill in `references/` (`rules.json`, or one file per entity). It counts a missing value as unknown, never as zero, and takes `--set name=value` with defaults from the rules file. All 39 rules files ran on generated sample rows; none against a live tenant.
- **Tool status** in every Q1 draft: what it needs, whether that tool exists today, and what the Skill does until it does. No draft calls a tool the connector does not list.
- **Fix Skills hand runs over.** The Q1 Fix Skills never call `create_job`: each fix is a run request for `drmm-run-quick-job` (`references/run-request.md`). Ticket writes go through `autotask-guarded-changes`. The Q4 Fix Skills Disk Space Rescue, Patch Failure Recovery and Reboot Debt Finder do the same since v0.2.0 (8 Dec 2026).
- **Jira:** `jira/` (build with `python3 _tools/build_jira.py` from the v2 drafts in Downloads): Initiative and three Epics v3, task cards per Epic, and `50-Skills-Tasks-v3.csv` (49 Tasks, Parent = Epic key).
- **To check:** Password Hygiene Report (Q1B-IT-1) reads metadata only, but the 29 Oct roadmap rule said no password Skills; Client Environment Review overlaps the installed `itglue-organization-overview` and `itglue-environment-review`.

Kaseya Automation Content Team · drafted 29 Oct 2026 · none of these has run against a live tenant yet.

**Sorted by release on disk:** `q4-2026/` (14), `q1-2027-phase-1/` (17), `q1-2027-phase-2/` (18), and `backlog/` for drafts that are not in the Jira Epics. All 49 named Skills of the Initiative are drafted (23 Nov 2026). `jira/` holds the Initiative, the three Epics (version 3) and one Task per Skill. A new Skill goes in its quarter's folder; set `quarter="q1-2027"` (or `q2-2027`, or `backlog`) in its spec and the generator writes it there. `_shared/` and `_tools/` stay at the top. The Q4 folder follows the Jira Epic RMM-31255 (v2, 18 Nov 2026).

| Skill | Quarter | Acts? | Script | Hand-written or generated |
|---|---|---|---|---|
| `_shared/quick-job-path.md` | shared | the shared six-step path | — | hand-written |
| `q4-2026/drmm-run-quick-job` | Q4 2026 (Q4-DR-4) | Quick Job, one device (the one place that acts) | — | hand-written, 18 Nov |
| `q4-2026/drmm-device-troubleshooter` | Q4 2026 (Q4-DR-5) | read and diagnose; hands every step to Run Quick Job | — | v0.3.0 from the installed v0.2.1, 18 Nov |
| `q4-2026/drmm-morning-pulse` | Q4 2026 (Q4-DR-7) | read only; hands fixes to Troubleshooter | — | v0.3.0 from the installed v0.2.15, new layout 18 Nov |
| `q4-2026/drmm-alert-noise-review` | Q4 2026 (Q4-DR-8) | read only; hands fixes to Troubleshooter | — | v0.2.0 from the installed v0.1.13, new layout 18 Nov |
| `q4-2026/drmm-stale-and-ghost-devices` | Q4 2026 (Q4-DR-9) | read only; never removes records | — | v0.2.0 from the installed v0.1.13, new layout 18 Nov |
| `q4-2026/drmm-disk-space-rescue-and-forecast` | Q4 2026 | reads; hands every fix to Run Quick Job | `disk_rank.py` | hand-written |
| `q4-2026/drmm-reboot-debt-finder` | Q4 2026 | reads; hands every restart to Run Quick Job | `reboot_rank.py` | hand-written |
| `q4-2026/drmm-patch-failure-recovery` | Q4 2026 | reads; hands every fix to Run Quick Job | `patch_cause.py` | hand-written |
| `q4-2026/itglue-documentation-coverage-league` | Q4 2026 | read only | `doc_league.py` | generated |
| `q4-2026/itglue-configuration-hygiene` | Q4 2026 | read only | `config_hygiene.py` | generated |
| `q4-2026/trifecta-close-out-sweep` | Q4 2026 | gated API batch (resolve alert, ticket note) | `close_out.py` | generated |
| `q4-2026/autotask-ticket-triage-and-routing` | Q4 2026 | read only; proposals go to `autotask-guarded-changes` | `triage_rank.py` | generated (`_tools/spec_triage.py`) |
| `q4-2026/autotask-stale-and-waiting-ticket-sweep` | Q4 2026 | read only; drafts nudges for a technician to post | `stale_rank.py` | generated (`_tools/spec_stale.py`) |
| `q4-2026/autotask-repeat-contact-and-duplicate-ticket-finder` | Q4 2026 | read only; proposes merges | `dup_find.py` | generated (`_tools/spec_dup.py`) |



To change a generated Skill, edit its spec in `_tools/` and run `python3 _tools/skillgen.py spec_<name>`. The generator overwrites SKILL.md and `references/` (not `scripts/`). The hand-written three are edited directly.

**Q4 2026 against the Jira Epic RMM-31255 (v2, 18 Nov 2026).** All 14 are in `q4-2026/`. Q4-DR-6 Print Spooler Reset was folded into the Device Troubleshooter's printing playbook on 18 Nov 2026, so there is no separate Skill and Q4 is 14 Skills. The Initiative stays at 50 Skills: 49 are named, and one slot is open to backfill (not decided yet). Q4-DR-7, DR-8 and DR-9 started as copies of the installed Skills (Oct 2026) and were moved to the new layout on 18 Nov 2026: scope statement, Start with, Ask next, hand-over rules, and hand-offs to the Troubleshooter and Run Quick Job. Findings and rules are unchanged. Edits here do not change the installed copies.

**Backlog (18 Nov 2026).** The six Datto RMM drafts of 29 Oct do not match the Jira names and are not in any Epic. They moved from `q4-2026/` to `backlog/` and keep their work for a later quarter. Their specs now say `quarter="backlog"`. Q1 Phase 1 has two near neighbours: Device Job History Review (Q1A-DR-5, close to the run review draft) and Security Agent Recovery (Q1A-DR-8, close to the EDR and Defender draft).

| Skill | Was planned for | Acts? | Script | Hand-written or generated |
|---|---|---|---|---|
| `backlog/drmm-rogue-and-competing-tool-cleanup` | Q4 2026 | Quick Job, one device | `tool_classify.py` | generated (`_tools/spec_rogue.py`) |
| `backlog/drmm-edr-and-defender-health` | Q4 2026 | Quick Job, one device | `av_health.py` | generated (`_tools/spec_edr.py`) |
| `backlog/drmm-agent-coverage-and-health` | Q4 2026 | Quick Job, one device | `agent_versions.py` | generated (`_tools/spec_agent.py`) |
| `backlog/drmm-job-and-automation-run-review` | Q4 2026 | read only | `job_review.py` | generated |
| `backlog/drmm-shadow-ai-inventory` | Q4 2026 | read only | `ai_match.py` + `catalogue.json` | generated |
| `backlog/drmm-windows-10-exit-planner` | Q4 2026 (read only) | upgrade run in 0.2.0, Q1 2027 | `win10_exit.py` | generated |

Two Jira Q4 Skills replaced earlier proposals: Q4-DR-4 Stopped Service Recovery and Q4-DR-5 Agent Check-in Repair became Run Quick Job and Device Troubleshooter. Stopped services and agent check-in are playbooks in the Troubleshooter (`references/playbooks.md`). Each script was run once on invented sample data. That is not a test against real API output: field names in the inputs are the Skill's own normalised names and must be checked against the connector on the first live run.
