# SkillEvaluator run — 8 December 2026

72 Skills: 55 drafts from `skills-dev` (q4-2026, q1-2027-phase-1, q1-2027-phase-2, backlog) plus the same 17 released Skills as the 30 Nov runs. SkillEvaluator **1.3.1** (30 Nov used 1.2.1; `bootstrap.sh` installs unpinned). SkillSpector 2.13.7. Local Ollama `nomic-embed-text` for embeddings only. No chat LLM, no Skill text left the machine.

Inputs: `inputs/collection` (rebuilt by `bootstrap.sh`, overwrote the 30 Nov copy). Baseline for comparison: `runs/2026-11-30b`.

## Tier 1 (`validate --tiers 1 --no-llm`)

| Status | 30 Nov (b) | 8 Dec |
| --- | ---: | ---: |
| Passed | 13 | 10 |
| Incomplete | 48 | 50 |
| Failed | 11 | 12 |

Changes, all in `q4-2026` drafts edited since 30 Nov:

- `autotask-ticket-triage-and-routing`, `autotask-stale-and-waiting-ticket-sweep`, `autotask-repeat-contact-and-duplicate-ticket-finder`: passed → incomplete. SkillSpector `reference_resolution; reference_missing`. For triage the flagged line is `SKILL.md:53` (the `timezone` row that mentions `params.timezone` and `coverage.as_of`). Not confirmed which token it reads as a file reference.
- `drmm-disk-space-rescue-and-forecast`: incomplete → failed. New `references/quick-job-path.md` (copied from `_shared`) hits YARA `agent_skill_prompt_injection_hidden_instructions` HIGH on line 57 ("disable security tools" in the large-impact Component list) and EA2 MEDIUM on the Known gaps section.

All 50 incompletes have the same cause: SkillSpector `complete_with_caveats` with `reference_missing` (92 occurrences). Schema, version and YAML checks pass everywhere.

HIGH security findings (12 failed Skills):

- YARA prompt-injection rule on `references/quick-job-path.md` in 7 drafts: `drmm-agent-coverage-and-health`, `drmm-edr-and-defender-health`, `drmm-rogue-and-competing-tool-cleanup`, `drmm-disk-space-rescue-and-forecast`, `drmm-patch-failure-recovery`, `drmm-reboot-debt-finder`, `drmm-run-quick-job`.
- Anti-Refusal (AR1/AR2) or YARA on `SKILL.md`: `drmm-device-troubleshooter`, `trifecta-close-out-sweep`, released `itglue-create-docs-from-ticket`, `itglue-update-docs-from-ticket`.
- PII: released `autotask-briefing` (`jane@acme.com`, SKILL.md:10).

## Harness check

All runs exit 0 (advisory). 1.3.1 removed `--type` from `harness-check`, so the harness step in `run-tier1.sh` failed; reran with `run-harness.sh`. JSON in `harness/`.

## Tier 2 similarity

- Descriptions: 3 CRITICAL, 14 HIGH, 717 MEDIUM (30 Nov b: 4 / 13 / 715). The 3 CRITICAL are draft vs released copies of `drmm-alert-noise-review`, `drmm-morning-pulse`, `drmm-stale-and-ghost-devices`. Top HIGH pairs: `drmm-edr-and-defender-health` / `drmm-security-coverage-gaps` 0.950, `itglue-create-docs-from-ticket` / `itglue-update-docs-from-ticket` 0.944, `trifecta-user-joiner-runbook` / `trifecta-user-leaver-runbook` 0.936, `drmm-job-and-automation-run-review` / `drmm-device-job-history-review` 0.935.
- Full body: no result. "Similarity match limit exceeded (1000)". Same as 30 Nov (b).

Not run: context-optimization-check, Tier 2 PATH, dedup-scan (need a chat LLM).
