# SkillEvaluator re-run after fixes — 8 December 2026

Same setup as `runs/2026-12-08` (SkillEvaluator 1.3.1, SkillSpector 2.13.7, local `nomic-embed-text`). Drafts re-copied from `skills-dev` after the fixes below. Released Skills: the three eval input copies were patched with `skill-eval/released-fixes-2026-12-08.patch`; the zips in `mcp-servers` were not changed.

## Fixes

- `skills-dev/_tools/skillgen.py` and 42 SKILL.md files: reference notes no longer name dev-repo paths (`_shared/scripts/tally.py`, `_shared/quick-job-path.md`). The Skill ships its own `scripts/tally.py` and `references/quick-job-path.md`.
- `_shared/quick-job-path.md`, its 7 copies, `drmm-run-quick-job` and `drmm-device-troubleshooter`: "disable security tools" is now "stop or remove antivirus or EDR" (YARA prompt-injection HIGH).
- `trifecta-close-out-sweep` and its spec: "Never judge an alert closed by reading its text." is now "An alert's text alone is not proof that it is closed." (Anti-Refusal AR2).
- Released patch: `autotask-briefing` example email is now `jane@example.com` (PII). Both itglue docs-from-ticket Skills: "Never say that no passwords or secrets were involved unless…" is now "Say that no passwords or secrets were involved only when…" (Anti-Refusal AR1).

Regeneration check: all spec modules regenerated and compared. Output matches the edited files except 4 Q4 Skills whose SKILL.md was hand-edited after the spec (`autotask-stale-and-waiting-ticket-sweep`, `autotask-ticket-triage-and-routing`, `autotask-repeat-contact-and-duplicate-ticket-finder`, `trifecta-close-out-sweep`). Those keep their hand edits; regenerating them would revert the 2–7 Dec changes.

## Tier 1

| Status | 8 Dec | 8 Dec after fixes |
| --- | ---: | ---: |
| Passed | 10 | 50 |
| Incomplete | 50 | 22 |
| Failed | 12 | 0 |

No HIGH or CRITICAL findings remain. No PII findings.

The 22 incompletes are SkillSpector `reference_missing` on backticked dotted names it reads as file paths: field names (`patch.status`, `company.id`, `coverage.as_of`, `bios.serialNumber`) and process names (`AEMAgent.exe`, `CagService.exe`). The files do not exist because they are not files. Not changed.

## Harness check

All exit 0.

## Tier 2 similarity (descriptions)

3 CRITICAL, 14 HIGH. Unchanged; the fixes did not touch descriptions. Full-body check still stops at the 1000-match limit.
