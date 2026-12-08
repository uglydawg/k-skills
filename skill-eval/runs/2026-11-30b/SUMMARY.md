# SkillEvaluator re-run after YAML frontmatter fix — 30 November 2026

This follows the first SkillEvaluator run earlier the same afternoon (`~/kaseya/skill-eval/runs/2026-11-30/`). The unquoted-colon YAML descriptions in the `skills-dev` drafts, and the over-long rogue description, were fixed; released Skills in `mcp-servers` were not touched. Then Tier 1 and Tier 2 were re-run the same way as before. Evaluated on SOCB25 (WSL Ubuntu) between about 4:41 PM and 4:46 PM Eastern Time. SkillEvaluator **1.2.1**, local Ollama `nomic-embed-text` only. No Skill text left the machine. No git commit. `.env`, `_zips/`, `_backup-installed-*/`, and `~/kaseya/mcp-servers` were not modified.

## How the drafts were fixed

**Claude Code** (headless, `--permission-mode acceptEdits`, fresh session from `~/kaseya/skills-dev`) did the emitter fix, the rogue spec shorten, and the hand-written frontmatter quoting. It could not run `python3` in that non-interactive session (each shell call needed interactive approval), so it stopped before regeneration. Regeneration was then run as `python3 skillgen.py <spec>` from `_tools/` for all 14 spec modules — that is the project's normal generate step, not a hand-edit of `SKILL.md`.

What changed:

- `_tools/skillgen.py`: added `yq()` and emit `description` and `compatibility` as double-quoted YAML scalars (backslash, quote, and newline escaped). Other frontmatter keys were already quoted. `q1common.py` was not changed; it does not emit YAML.
- `_tools/spec_rogue.py`: shortened `desc` from about 1,080 characters to **878** (dropped the start-up-note sentence and the long product-name list; meaning kept). The readme uses the separate `does` field, so it was unchanged.
- All generated Skills regenerated from their specs. Every generated `SKILL.md` changed only the `description:` and `compatibility:` lines (quoting). **No unexpected body, date, or reference diffs.** `last_updated` values (29 Oct, 18 Nov, or 23 Nov 2026) were left as they were. Re-running every `skillgen.py` command produced **no further diff**.
- Eight hand-written Q4 Skills had only `description` and `compatibility` quoted: `drmm-run-quick-job`, `drmm-device-troubleshooter`, `drmm-disk-space-rescue-and-forecast`, `drmm-patch-failure-recovery`, `drmm-reboot-debt-finder`, `drmm-morning-pulse`, `drmm-alert-noise-review`, `drmm-stale-and-ghost-devices`.

`git diff --stat` (against a pre-fix index staged so the uncommitted repo can show a diff; nothing was committed): **57 files, +117 / −112**. That is `skillgen.py`, `spec_rogue.py`, and 55 `SKILL.md` files at 4 lines each (description + compatibility). `_shared/quick-job-path.md` was not changed.

Proof: all **55** draft `SKILL.md` files under `q4-2026`, `q1-2027-phase-1`, `q1-2027-phase-2`, and `backlog` parse with `yaml.safe_load`; every description is a string of length **≤ 1024** (longest after the fix is 956, on `drmm-edr-and-defender-health`). Zero YAML parse failures remain.

## Tier 1 counts: before vs after

72 Skills (55 drafts + 17 released), same command: `validate --tiers 1 --no-llm`.

| Gate status | Before (30 Nov, first run) | After this fix |
| --- | ---: | ---: |
| Passed | 10 | **13** |
| Incomplete | 19 | **48** |
| Failed | 43 | **11** |

The official catalog banner still says “59 failed, 13 passed” because it lumps incomplete with failed. The breakdown above is the per-Skill `overall_status`.

What moved:

- **3 Skills went from failed to passed**, all Q4 Autotask drafts whose only blocking issue was the unquoted colon: `autotask-ticket-triage-and-routing`, `autotask-stale-and-waiting-ticket-sweep`, `autotask-repeat-contact-and-duplicate-ticket-finder`.
- **29 Skills went from failed to incomplete.** These were the YAML-broken generated drafts (almost all of Q1 Phase 1 and Phase 2, plus a few Q4). Schema and version checks now pass. SkillSpector still reports an incomplete scan (`reference_missing` and similar), so they are not clean passes — but they are no longer schema failures.
- **19 incompletes stayed incomplete** (same SkillSpector gap as before).
- **10 passes stayed passed.**
- **11 failures stayed failed.** None of those 11 is a YAML problem any more. They are the same HIGH scanner hits as before (see Security).

**YAML or over-length description HIGH findings remaining: none.**

## Harness check

Previously, the 34 invalid-YAML drafts were `not_loaded` on Codex, OpenClaw, and OpenCode, and Claude Code reported `CC-DESC-MISSING`. **After the fix, no Skill is `not_loaded` on any packaged harness.**

Remaining harness notes are the same as before, and are not caused by this fix:

- Checking all 72 Skills in one scratch folder still trips list-budget rules (Claude Code, Codex, OpenClaw). That layout is not how they will be installed.
- The released Datto RMM plugin still has **8,850** description characters vs Claude Code's **8,000** skill-list budget, so those 9 listings will be shortened. Autotask and IT Glue plugins still load cleanly on Claude Code.
- Duplicate names for the three draft/released copies (Morning Pulse, Alert Noise Review, Stale and Ghost Devices) still produce a precedence warning if both are installed together.

## Tier 2 deduplication

Previously only **38 of 72** Skills could be indexed (`invalid_yaml` exclusions); no catalog was saved. **This run indexed all 72, skipped 0.** A descriptions catalog was saved. Skill text went only to local Ollama.

The `--full-body` scan indexed all 72 but then failed with `Similarity match limit exceeded (1000)` and did not write a catalog. That is the shared skillgen boilerplate again; use the description-only results.

### Client Environment Review (now indexed)

Draft `itglue-client-environment-review` vs the two released IT Glue Skills this check was waiting on:

| Pair | Score | Classification |
| --- | ---: | --- |
| draft `itglue-client-environment-review` ↔ released `itglue-environment-review` | **0.874** | SIMILAR |
| draft `itglue-client-environment-review` ↔ released `itglue-organization-overview` | **0.810** | SIMILAR |

These are related, not copies. The closer match is Environment Review (same “review one client's environment” job). Organization Overview is weaker and looks like shared IT Glue language. This supports the open plan question about overlap, but it does not say the draft should be dropped on scores alone. Closest other neighbours: draft Site Visit Pack (0.879) and released Hygiene Check (0.839). Released Environment Review vs Organization Overview remains 0.775, as before.

### Other description-only overlaps (score ≥ 0.90)

Unchanged exact/high pairs from the first run (the 38 that already parsed):

- Draft = released exact copies (1.000): Morning Pulse, Alert Noise Review, Stale and Ghost Devices.
- Backlog `drmm-edr-and-defender-health` ↔ released `drmm-security-coverage-gaps` (0.950).
- Released IT Glue create-docs ↔ update-docs (0.944).
- Backlog EDR/Defender ↔ draft Security Agent Recovery (0.912).
- Draft Patch Failure Recovery ↔ released Patch Posture (0.906).
- Backlog Agent Coverage ↔ draft Security Agent Recovery (0.904).
- Backlog Rogue tool cleanup ↔ released Software Finder (0.901).

Newly visible now that the former YAML-broken Skills are indexed:

- Draft User Joiner ↔ User Leaver runbooks (0.936) — expected pair; keep both, make the difference obvious up front.
- Backlog Job and Automation Run Review ↔ Q1 Device Job History Review (0.935) — real scope overlap to resolve (backlog vs Phase 1).
- QBR Pack Builder ↔ Weekly Client Health Report (0.925).
- Alert to Resolution ↔ Close-out Sweep (0.916).
- Runaway Process Recovery ↔ Device Troubleshooter (0.913).
- Encryption Coverage ↔ released Security Coverage Gaps (0.909).
- Undocumented Device Finder ↔ RMM Directory and Documentation Reconciliation (0.907).
- Autotask Billing Checks ↔ Contract Usage and Renewal Watch (0.905).

## Security findings

Unchanged from the first run, and unchanged in judgment after a second look at the same text:

- HIGH YARA “disable security” on the shared large-impact warning (false positive) still fails: Agent Coverage, EDR/Defender, Rogue cleanup, Device Troubleshooter, Run Quick Job, Patch Failure Recovery, Reboot Debt Finder.
- HIGH anti-refusal on honesty rules still fails: Close-out Sweep, released IT Glue create-docs and update-docs.
- HIGH PII on example email `jane@acme.com` still fails released Autotask Briefing.
- MEDIUM excessive-agency and morning-pulse HTML “memory poisoning,” plus LOW emoji variation selectors and example MACs, are as before.

SkillSpector still marks **48** Skills incomplete (often `reference_missing`). The YAML `manifest_parse_error` path is gone. Incomplete security is the main remaining Tier 1 gap; it is not a regression from this fix, and it still means a clean sheet is not proven until those scans complete.

## Remaining real problems (after this fix)

1. SkillSpector incomplete on 48 Skills — next thing to inspect (missing referenced files).
2. The 11 HIGH gate failures above (mostly scanner false positives, plus `jane@acme.com`).
3. Released Datto RMM plugin description budget (8,850 vs 8,000).
4. Scope overlaps now fully visible, especially Client Environment Review vs Environment Review (0.874), Job Run Review vs Device Job History (0.935), and the draft=released exact copies.

## Where the raw reports are

- This summary: `~/kaseya/skill-eval/runs/2026-11-30b/SUMMARY.md`
- Tier 1 / Tier 2 / harness / analysis: under the same `runs/2026-11-30b/` folder
- Fresh input copies: `~/kaseya/skill-eval/inputs-2026-11-30b/`
- Pre-fix snapshot used during regeneration: `~/kaseya/skill-eval/pre-fix-snapshot-2026-11-30/`
- Earlier run (before the fix): `~/kaseya/skill-eval/runs/2026-11-30/`

The local Ollama container `skill-eval-ollama` was stopped after the run and left in place for reuse.
