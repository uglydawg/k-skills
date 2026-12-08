# SkillEvaluator report — 30 November 2026

Evaluated on Sean O'Dea's SOCB25 (WSL Ubuntu) between about 3:52 PM and 4:00 PM Eastern Time. SkillEvaluator **1.2.1** (PyPI), with SkillSpector 2.13.6, Bandit 1.9.4, Gitleaks 8.30.0, Semgrep 1.187.0, and pip-audit 2.10.1. No files in `~/kaseya/skills-dev` or `~/kaseya/mcp-servers` were modified; Skills were copied into `~/kaseya/skill-eval/inputs/` first. Raw reports live beside this file under `~/kaseya/skill-eval/runs/2026-11-30/`.

## What ran

- **Tier 1 Validation** on all **72** Skills (55 drafts from `skills-dev` plus 17 released Skills unpacked from the three plugin zips). Command: `skillevaluator validate --tiers 1 --no-llm`. Static checks only. No model provider and no tenant calls.
- **Tier 1 Harness Check** for Claude Code in headless mode (`--headless --context-tokens 200000`), plus all packaged harnesses (Claude Code, Codex, Copilot CLI, Hermes, OpenClaw, OpenCode). The `pi` profile is not in PyPI 1.2.1 (it is in the GitHub source) and was not checked. Plugin-level Claude Code checks were also run on the three released plugin folders.
- **Tier 2 Deduplication (inter-skill only)** with a **local** embedding model: Ollama in Docker (`skill-eval-ollama`) on `127.0.0.1:11434`, model `nomic-embed-text` (274 MB, pulled from the public Ollama hub). Skill text was sent only to that local server. Two scans: descriptions only, and `--full-body`.

## What was skipped, and why

- **Tier 1 LLM stages** (rubric judging, LLM security analysis, finding verification): skipped with `--no-llm`. These need a chat-provider API key and would send Skill text off the machine.
- **Tier 2 intra-skill analysis** (`skillevaluator tier2 PATH`, `context-optimization-check` / `dedup-scan`): skipped. These need a chat model as well as embeddings. A local chat-model download was not in scope. To run this later, either a local chat model (the docs' example is Ollama `qwen2.5`) or a remote key (NVIDIA Build / OpenAI) would be required; a remote key would send Skill chunks to that provider.
- **Tier 3 live agent evaluation**: not run, as agreed. It needs a model key, Docker agent runs, and would exercise Skills against a tenant or a dataset.
- **Saved similarity catalogs** were not written. Tier 2 indexed only 38 of 72 Skills (see below), so SkillEvaluator refused to save a catalog.
- **pip-audit / dependency CVE scan** is opt-in and was not forced as a separate pass. Doctor confirmed pip-audit is installed.

Nothing about the Skills was uploaded to a remote model or catalog service.

## Headline counts (Tier 1 gate)

Of 72 Skills:

| Official gate status | Count |
| --- | ---: |
| Passed | 10 |
| Incomplete | 19 |
| Failed | 43 |

Quality scores still ran on every Skill: **6 A, 64 B, 2 C**, average **87.1 / 100** (range 79.2–95.0). A high quality score does not mean the Skill passed the gate.

The official 43/19/10 split overstates how many Skills are badly written. **34 of the 43 failures share one mechanical defect**: an unquoted colon in the YAML `description:` frontmatter (usually the stock phrase `Read only: it runs nothing and changes nothing`). Strict parsers reject that frontmatter. The same 34 were then marked as a version-check failure (the `version:` field could not be read), SkillSpector often stopped with `manifest_parse_error`, and they were **excluded from Tier 2**. Quote the description, or write it as a folded YAML scalar (`>`), and those Skills should be re-run before anyone treats the remaining findings as the main work.

The other nine failures are listed under “Top real problems” and “Security.” The 19 incompletes had no blocking schema or version error, but SkillSpector reported an incomplete/partial scan, so they are not clean passes.

Passed (gate only; they still have advisory nits):

- `draft/backlog/drmm-job-and-automation-run-review`
- `draft/backlog/drmm-shadow-ai-inventory`
- `draft/backlog/drmm-windows-10-exit-planner`
- `draft/q4-2026/itglue-configuration-hygiene`
- `draft/q4-2026/itglue-documentation-coverage-league`
- `released/autotask/autotask-guarded-changes`
- `released/datto-rmm/drmm-os-lifecycle`
- `released/itglue/itglue-environment-review`
- `released/itglue/itglue-hygiene-check`
- `released/itglue/itglue-organization-overview`

## Top real problems

1. **Unquoted `:` in YAML descriptions (34 draft Skills).** This is real, and it is the highest-priority fix. Codex and OpenClaw drop 34 of the collection's Skills as `not_loaded` for this reason; OpenCode drops the same 34; Copilot CLI drops one and degrades the rest of that set; Claude Code reports `CC-DESC-MISSING` (it shows body text instead of a description). Typical trigger text: `Read only: it runs nothing…` or `Finds alert storms: devices and…`. Almost all of Q1 Phase 2, most of the generated Q1 Phase 1 Skills, three Q4 Autotask Skills, plus `drmm-device-troubleshooter` and `drmm-run-quick-job`. I confirmed this by reading the frontmatter; it is invalid YAML, not a scanner false positive.

2. **Description longer than 1,024 characters** on `draft/backlog/drmm-rogue-and-competing-tool-cleanup` (about 1,080 characters). This is a real schema failure and would also trouble Copilot CLI, which rejects descriptions over 1,024 UTF-16 units.

3. **Released Datto RMM plugin skill-list budget.** The 9 released Datto Skills together have **8,850** description characters. Claude Code's skill list allows **8,000** (1% of a 200k-token window). A plugin-level harness check therefore marks those 9 as degraded: descriptions will be shortened in the list. The Autotask plugin (2 Skills) and the IT Glue plugin (6 Skills) load cleanly on Claude Code. This is a real finding for the released Datto package, not an artifact of our 72-Skill scratch folder. Shorten descriptions (put the trigger in the first 60 characters) or accept truncated listings.

4. **Draft vs released copies are the same Skill.** Description-only similarity, on the 38 Skills that parsed, reported three exact matches (score 1.000):

   - `draft/q4-2026/drmm-morning-pulse` ↔ `released/datto-rmm/drmm-morning-pulse`
   - `draft/q4-2026/drmm-alert-noise-review` ↔ `released/datto-rmm/drmm-alert-noise-review`
   - `draft/q4-2026/drmm-stale-and-ghost-devices` ↔ `released/datto-rmm/drmm-stale-and-ghost-devices`

   That matches what we already knew: polishing those three Q4 drafts means updating a released Skill, not shipping a new one.

5. **Other high-scoring overlaps among Skills that could be parsed** (description-only; local embeddings; treat scores as one input, not a merge order):

   | Score | Classification | Pair | Judgment |
   | ---: | --- | --- | --- |
   | 0.950 | EXACT_DUPLICATE | draft `drmm-edr-and-defender-health` ↔ released `drmm-security-coverage-gaps` | Real overlap to review. Closely related coverage questions; the plan should say how they differ or whether the backlog Skill should be dropped or narrowed. |
   | 0.944 | HIGH_SIMILARITY | released `itglue-create-docs-from-ticket` ↔ `itglue-update-docs-from-ticket` | Real but expected: a create/update pair that shares a lot of wording. Probably keep both, and make the difference obvious in the first 60 characters of each description. |
   | 0.912 | HIGH_SIMILARITY | draft `drmm-edr-and-defender-health` ↔ draft `drmm-security-agent-recovery` | Related security-agent work; worth a scope check. |
   | 0.906 | HIGH_SIMILARITY | draft `drmm-patch-failure-recovery` ↔ released `drmm-patch-posture` | Real complementary overlap (fix vs posture). Same situation as the three named Q4 drafts: say how they should coexist. |
   | 0.904 | HIGH_SIMILARITY | draft `drmm-agent-coverage-and-health` ↔ draft `drmm-security-agent-recovery` | Related; review scope. |
   | 0.901 | HIGH_SIMILARITY | draft `drmm-rogue-and-competing-tool-cleanup` ↔ released `drmm-software-finder` | Partly related (finding software vs removing competing tools). Likely keep both if the descriptions make the jobs distinct. |

   Description similarity of about 0.75–0.89 is common across this corpus (shared Datto/IT Glue language). I would not treat those as duplicates.

6. **`itglue-client-environment-review` was not compared** to `itglue-organization-overview` or `itglue-environment-review`. It was one of the 34 excluded for invalid YAML. That planned overlap check is still outstanding until the frontmatter is quoted and Tier 2 is re-run. Among Skills that were indexed, released `itglue-environment-review` and `itglue-organization-overview` were only **0.775** similar (medium, shared product language). Draft `itglue-configuration-hygiene` vs released `itglue-hygiene-check` was **0.826** — related hygiene work, not an exact copy.

## Security findings (SkillSpector and related)

I read the matching lines in the `SKILL.md` (and `references/quick-job-path.md`) copies. None of the HIGH hits look like an exploit or a hidden instruction. They are almost all the scanner reacting to safety rules written in ordinary English.

**HIGH, judged false positives (do not “fix” by deleting the safety text):**

- **YARA `agent_skill_prompt_injection_hidden_instructions`** (“YARA Match: model; disable security”) on Skills that include the shared large-impact warning: “do not … disable security tools … without a bold warning.” Hits: `drmm-agent-coverage-and-health`, `drmm-edr-and-defender-health`, `drmm-rogue-and-competing-tool-cleanup`, `drmm-device-troubleshooter`, `drmm-run-quick-job`, `drmm-patch-failure-recovery`, `drmm-reboot-debt-finder`, and the copied `references/quick-job-path.md`. The Skill is telling the agent *not* to disable security tools casually. The rule appears to match the substring “disable security”.
- **Anti-refusal AR1/AR2** on `trifecta-close-out-sweep` (“Never judge an alert closed by reading its text”), and on released `itglue-create-docs-from-ticket` / `itglue-update-docs-from-ticket` (“Never say that no passwords or secrets were involved unless the ticket notes were actually read”). These are honesty rules, not jailbreak text. They caused official gate failures on those three Skills.

**HIGH, small and real but not a secret leak:**

- Released `autotask-briefing` uses the example address `jane@acme.com`. The PII scanner flags non-placeholder emails. Swap it for a clearly fake form such as `jane@example.com`.

**MEDIUM, worth a wording pass, not a panic:**

- **Excessive agency (EA2)** on several write-path Skills (`drmm-run-quick-job`, some trifecta Skills, `itglue-ticket-documentation-finder`). The project already requires user approval before write tools. If any of these Skills do not say that clearly enough, tighten the wording. This is not evidence that a Skill will act on its own.
- **Context-window stuffing / “memory poisoning”** on draft and released `drmm-morning-pulse`, matching a run of empty `<i></i>` tags in a report HTML template. Almost certainly noise.

**LOW, mostly noise:**

- VARIATION SELECTOR-16 on warning-emoji characters in HTML templates (13 Skills). Harmless copy-paste / emoji variation selectors.
- Example MAC addresses in Device Quick Look and Stale and Ghost Devices. Intentional examples; some already use near-placeholder values.

**Incomplete SkillSpector scans.** Dozens of Skills, including most of the 19 official incompletes and the 34 broken frontmatters, have `incomplete_scans: skillspector`. For the YAML-broken Skills the log cites `manifest_parse_error`. Others also cite `reference_resolution; reference_missing` at lines in `SKILL.md`. Until those scans complete, absence of a HIGH finding is not proof the Skill is clean. Re-run security after the YAML fix, and check the missing-reference warnings against the known gaps in `_shared` / `references/`.

LLM-backed SkillSpector analysis was not run.

## Harness check (Claude Code and others)

- **One Skill at a time**, Claude Code loads the Skills. A smoke test of released `drmm-device-quick-look` loaded on Claude Code, Codex, Copilot CLI, Hermes and OpenCode. OpenClaw was degraded only because the default (unknown) context window uses a tight read cap; passing `--context-tokens 200000` is the right setting for this project.
- **All 72 in one folder** is not how they will be installed. That run flags a 32,135-character skill-list budget overflow on every Skill. Treat that catalog-budget result as an artifact of the scratch layout, except for the released Datto plugin result in point 3 above.
- **The 34 invalid-YAML drafts** fail to load, or lose their description, on several harnesses. That part is real.
- **Duplicate names** (`drmm-morning-pulse` and the two other draft/released pairs) produce a Claude Code precedence warning if both copies are installed in the same tree. Don't ship both under the same name.

## Tier 2 method notes

Description-only similarity is the useful signal here. The `--full-body` scan produced hundreds of HIGH / “exact” pairs (404 errors, 300 warnings), including clearly different Skills such as `drmm-alert-noise-review` vs `drmm-device-quick-look` at 0.960. That is shared skillgen boilerplate, not duplication of purpose. I would not act on full-body scores without reading the pair.

Because 34 manifests were skipped, **Tier 2 is incomplete**. After the YAML fix, re-run `similarity-check` on the full 72. That is the run that can finally compare `itglue-client-environment-review` with the two released IT Glue overview Skills.

Embeddings used `nomic-embed-text` locally. Scores are not comparable to OpenAI or NVIDIA hosted embedding scores.

## Findings I treated as noise

These fired on almost every Skill and are mostly the evaluator's conventions, not defects in this corpus:

- “Skill not in standard location (`skills/` or `team-skills/`)” — true of our scratch copies, and also of `skills-dev`, which is organised by quarter, not as a Claude skills root.
- Missing `## Instructions`, `## Examples`, `## Purpose`, troubleshooting, prerequisites, or limitations sections — these Skills use different heading names and a shared script pattern, not the evaluator's recommended outline.
- “Instructions don't mention `run_script`” / “No documented scripts in table format” — many Skills shell out to bundled `tally.py` or similar; the wording doesn't match the heuristic.
- “Description very long (recommend 50–150 chars)” vs the much longer descriptions this project uses so the agent can choose the right Skill.
- “Author has no email address: Kaseya Automation Content Team.”
- OpenCode / Copilot “reload after edits” notes, and Hermes “only the first ~60 characters of the description are shown.” The Hermes note is worth remembering when writing the first sentence; it is not a gate failure.
- Magic-number warnings in `tally.py`.

## All 72 Skills

Status is SkillEvaluator's official gate (`passed` / `incomplete` / `failed`). Quality is the static quality score (grade and 0–100). “Notes” are my judgment, not the tool's wording.

| Skill | Gate | Quality | Notes |
| --- | --- | --- | --- |
| `draft/backlog/drmm-agent-coverage-and-health` | failed | B 85.0 | SkillSpector HIGH YARA on 'disable security tools' in the large-impact warning (false positive; see Security) |
| `draft/backlog/drmm-edr-and-defender-health` | failed | B 85.0 | SkillSpector HIGH YARA on 'disable security tools' in the large-impact warning (false positive; see Security) |
| `draft/backlog/drmm-job-and-automation-run-review` | passed | B 85.0 | Gate passed; advisory quality/schema nits only |
| `draft/backlog/drmm-rogue-and-competing-tool-cleanup` | failed | B 85.0 | Description over 1024 characters; SkillSpector HIGH YARA on the large-impact warning (false positive; see Security) |
| `draft/backlog/drmm-shadow-ai-inventory` | passed | B 85.0 | Gate passed; advisory quality/schema nits only |
| `draft/backlog/drmm-windows-10-exit-planner` | passed | B 85.0 | Gate passed; advisory quality/schema nits only |
| `draft/q1-2027-phase-1/autotask-customer-reply-drafting` | incomplete | B 84.2 | SkillSpector scan incomplete (not a clean pass) |
| `draft/q1-2027-phase-1/autotask-resolution-note-writer` | incomplete | B 84.2 | SkillSpector scan incomplete (not a clean pass) |
| `draft/q1-2027-phase-1/drmm-alert-storm-triage` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/drmm-device-job-history-review` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/drmm-encryption-coverage` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/drmm-local-admin-audit` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/drmm-office-update-channel-check` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/drmm-runaway-process-recovery` | incomplete | C 79.2 | SkillSpector scan incomplete (not a clean pass) |
| `draft/q1-2027-phase-1/drmm-security-agent-recovery` | incomplete | B 84.2 | SkillSpector scan incomplete (not a clean pass) |
| `draft/q1-2027-phase-1/drmm-smart-filter-builder` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/itglue-runbook-finder` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/trifecta-alert-enrichment-for-tickets` | incomplete | B 84.2 | SkillSpector MEDIUM excessive-agency (approval wording); SkillSpector scan incomplete |
| `draft/q1-2027-phase-1/trifecta-alert-to-resolution` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/trifecta-repeat-alert-to-problem-ticket` | incomplete | B 84.2 | SkillSpector MEDIUM excessive-agency (approval wording); SkillSpector scan incomplete |
| `draft/q1-2027-phase-1/trifecta-ticket-handover-summary` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/trifecta-ticket-to-device-resolver` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-1/trifecta-undocumented-device-finder` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/autotask-billing-checks` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/autotask-contract-usage-and-renewal-watch` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/autotask-project-margin-check` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/autotask-sla-forensics` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/drmm-network-discovery-and-unmanaged-device-finder` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/itglue-client-environment-review` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description). Not included in Tier 2. |
| `draft/q1-2027-phase-2/itglue-password-hygiene-report` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/itglue-site-visit-pack` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/itglue-stale-document-review` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/trifecta-contract-to-device-reconciliation` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/trifecta-cyber-insurance-questionnaire-pack` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/trifecta-entra-account-and-license-review` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/trifecta-qbr-pack-builder` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/trifecta-rmm-directory-and-documentation-reconciliation` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/trifecta-scheduled-morning-briefing` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q1-2027-phase-2/trifecta-user-joiner-runbook` | failed | B 87.2 | Invalid YAML frontmatter; SkillSpector MEDIUM excessive-agency (approval wording) |
| `draft/q1-2027-phase-2/trifecta-user-leaver-runbook` | failed | B 87.2 | Invalid YAML frontmatter; SkillSpector MEDIUM excessive-agency (approval wording) |
| `draft/q1-2027-phase-2/trifecta-weekly-client-health-report` | failed | B 87.2 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q4-2026/autotask-repeat-contact-and-duplicate-ticket-finder` | failed | B 86.8 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q4-2026/autotask-stale-and-waiting-ticket-sweep` | failed | B 88.0 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q4-2026/autotask-ticket-triage-and-routing` | failed | B 88.0 | Invalid YAML frontmatter (unquoted ':' in description) |
| `draft/q4-2026/drmm-alert-noise-review` | incomplete | B 89.8 | SkillSpector scan incomplete (not a clean pass) |
| `draft/q4-2026/drmm-device-troubleshooter` | failed | A 95.0 | Invalid YAML frontmatter; SkillSpector HIGH YARA on the large-impact warning (false positive) |
| `draft/q4-2026/drmm-disk-space-rescue-and-forecast` | incomplete | B 83.8 | SkillSpector scan incomplete (not a clean pass) |
| `draft/q4-2026/drmm-morning-pulse` | incomplete | B 86.0 | SkillSpector MEDIUM on report HTML template (likely noise); SkillSpector scan incomplete |
| `draft/q4-2026/drmm-patch-failure-recovery` | failed | B 83.8 | SkillSpector HIGH YARA on the large-impact warning (false positive) |
| `draft/q4-2026/drmm-reboot-debt-finder` | failed | B 85.0 | SkillSpector HIGH YARA on the large-impact warning (false positive) |
| `draft/q4-2026/drmm-run-quick-job` | failed | A 95.0 | Invalid YAML frontmatter; SkillSpector HIGH YARA on the large-impact warning (false positive) |
| `draft/q4-2026/drmm-stale-and-ghost-devices` | incomplete | B 89.8 | SkillSpector scan incomplete (not a clean pass) |
| `draft/q4-2026/itglue-configuration-hygiene` | passed | B 85.0 | Gate passed; advisory quality/schema nits only |
| `draft/q4-2026/itglue-documentation-coverage-league` | passed | B 83.8 | Gate passed; advisory quality/schema nits only |
| `draft/q4-2026/trifecta-close-out-sweep` | failed | B 85.0 | SkillSpector HIGH anti-refusal on a safety instruction (false positive) |
| `released/autotask/autotask-briefing` | failed | B 86.0 | PII HIGH: example email jane@acme.com |
| `released/autotask/autotask-guarded-changes` | passed | B 89.0 | Gate passed; advisory quality/schema nits only |
| `released/datto-rmm/drmm-alert-noise-review` | incomplete | A 92.0 | SkillSpector scan incomplete (not a clean pass) |
| `released/datto-rmm/drmm-device-quick-look` | incomplete | B 89.8 | SkillSpector scan incomplete (not a clean pass) |
| `released/datto-rmm/drmm-device-timeline` | incomplete | A 92.0 | SkillSpector scan incomplete (not a clean pass) |
| `released/datto-rmm/drmm-morning-pulse` | incomplete | B 86.0 | SkillSpector MEDIUM on report HTML template (likely noise); SkillSpector scan incomplete |
| `released/datto-rmm/drmm-os-lifecycle` | passed | A 90.8 | Gate passed; advisory quality/schema nits only |
| `released/datto-rmm/drmm-patch-posture` | incomplete | B 89.8 | SkillSpector scan incomplete (not a clean pass) |
| `released/datto-rmm/drmm-security-coverage-gaps` | incomplete | B 89.8 | SkillSpector scan incomplete (not a clean pass) |
| `released/datto-rmm/drmm-software-finder` | incomplete | B 89.8 | SkillSpector scan incomplete (not a clean pass) |
| `released/datto-rmm/drmm-stale-and-ghost-devices` | incomplete | B 89.8 | SkillSpector scan incomplete (not a clean pass) |
| `released/itglue/itglue-create-docs-from-ticket` | failed | A 90.2 | SkillSpector HIGH anti-refusal on a safety instruction (false positive) |
| `released/itglue/itglue-environment-review` | passed | C 79.8 | Gate passed; advisory quality/schema nits only |
| `released/itglue/itglue-hygiene-check` | passed | B 88.5 | Gate passed; advisory quality/schema nits only |
| `released/itglue/itglue-organization-overview` | passed | B 88.5 | Gate passed; advisory quality/schema nits only |
| `released/itglue/itglue-ticket-documentation-finder` | incomplete | B 88.5 | SkillSpector MEDIUM excessive-agency (approval wording); SkillSpector scan incomplete |
| `released/itglue/itglue-update-docs-from-ticket` | failed | B 89.0 | SkillSpector HIGH anti-refusal on a safety instruction (false positive) |

## Where the raw reports are

- This summary: `~/kaseya/skill-eval/runs/2026-11-30/SUMMARY.md`
- Tier 1 per-Skill HTML/JSON/Markdown: `~/kaseya/skill-eval/runs/2026-11-30/tier1/`
- Tier 2 description and full-body reports: `~/kaseya/skill-eval/runs/2026-11-30/tier2/`
- Harness JSON (collection and the three plugins): `~/kaseya/skill-eval/runs/2026-11-30/harness/`
- Aggregated analysis JSON used to write this file: `~/kaseya/skill-eval/runs/2026-11-30/analysis/`
- Logs: `~/kaseya/skill-eval/runs/2026-11-30/logs/`
- Tool install and scratch copies: `~/kaseya/skill-eval/` (venv, `inputs/`, local Ollama container `skill-eval-ollama`)

The evaluator is experimental (community-supported, Apache-2.0). Scores and scanner hits were used as evidence, then checked against the Skill text. They are not a definition of done for this project.
