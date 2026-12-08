# Q1 2027 Phase 1: 17 Skills, connecting the three products

**Parent:** RMM-31254 (50 Skills for Autotask, IT Glue, Datto RMM and the Trifecta)
**Target Launch Quarter:** 2027-Q1 (proposed), Phase 1

---

### Epic outcome

Deliver 17 Skills in Q1 2027 Phase 1: Autotask 2, IT Glue 1, Datto RMM 8, Trifecta 6. Three are ready on today's tools and 14 are partial, waiting on tools from the product teams. The Skills connect the three products and add more remediations.

The timing is proposed. The owning teams have not yet confirmed it.

### Skills in this Epic

**Name status:** *Confirmed* is in the Skills Roadmap. *Proposed* is a working name for review. **Type:** *Fix* completes an approved fix after one technician approval. *Find* reports and recommends only.

| ID | Skill | Product | Type | Main tool dependency | Name status | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| Q1A-AT-1 | Customer Reply Drafting | Autotask | Find | Internal or customer-facing note | Confirmed | TBD |
| Q1A-AT-2 | Resolution Note Writer | Autotask | Find | Close a ticket; note visibility | Proposed | TBD |
| Q1A-IT-1 | Runbook Finder | IT Glue | Find | Document content search | Proposed | TBD |
| Q1A-DR-1 | Encryption Coverage | Datto RMM | Find | Read encryption | Confirmed | TBD |
| Q1A-DR-2 | Local Admin Audit | Datto RMM | Find | Read local admins | Proposed | TBD |
| Q1A-DR-3 | Office Update Channel Check | Datto RMM | Find | Read Office channel | Proposed | TBD |
| Q1A-DR-4 | Alert Storm Triage | Datto RMM | Find | Lift the 50-alert cap | Proposed | TBD |
| Q1A-DR-5 | Device Job History Review | Datto RMM | Find | Device job history | Proposed | TBD |
| Q1A-DR-6 | Smart Filter Builder | Datto RMM | Find | Create a filter | Proposed | TBD |
| Q1A-DR-7 | Runaway Process Recovery | Datto RMM | Fix | Today's tools | Proposed | TBD |
| Q1A-DR-8 | Security Agent Recovery | Datto RMM | Fix | Today's tools | Proposed | TBD |
| Q1A-TF-1 | Alert-to-Resolution | Trifecta | Fix | Device mapping; close a ticket | Confirmed | TBD |
| Q1A-TF-2 | Ticket-to-Device Resolver | Trifecta | Find | Autotask to Datto RMM device mapping | Proposed | TBD |
| Q1A-TF-3 | Alert Enrichment for Tickets | Trifecta | Find | Autotask to Datto RMM device mapping | Proposed | TBD |
| Q1A-TF-4 | Repeat Alert to Problem Ticket | Trifecta | Find | Device mapping; device job history | Proposed | TBD |
| Q1A-TF-5 | Undocumented Device Finder | Trifecta | Find | IT Glue flexible assets | Proposed | TBD |
| Q1A-TF-6 | Ticket Handover Summary | Trifecta | Find | Document content search | Proposed | TBD |

Which three Skills are ready on today's tools is still to be confirmed. The two Fix Skills in Datto RMM (Q1A-DR-7, Q1A-DR-8) are the likely candidates.

### Skill drafts and Tasks (version 3, 23 Nov 2026)

Each Skill below is drafted in the Skills repository and has one Task in this Epic (`50-Skills-Tasks-v3.csv`).

| ID | Skill | Folder | Draft | Kind | Requested tools |
| --- | --- | --- | --- | --- | --- |
| Q1A-AT-1 | Customer Reply Drafting | `q1-2027-phase-1/autotask-customer-reply-drafting` | v0.1.0 | Find, drafts a ticket write | Customer-facing note visibility |
| Q1A-AT-2 | Resolution Note Writer | `q1-2027-phase-1/autotask-resolution-note-writer` | v0.1.0 | Find, drafts a ticket write | Close a ticket; note visibility |
| Q1A-IT-1 | Runbook Finder | `q1-2027-phase-1/itglue-runbook-finder` | v0.1.0 | Find | Document content search |
| Q1A-DR-1 | Encryption Coverage | `q1-2027-phase-1/drmm-encryption-coverage` | v0.1.0 | Find | Read encryption state |
| Q1A-DR-2 | Local Admin Audit | `q1-2027-phase-1/drmm-local-admin-audit` | v0.1.0 | Find | Read local admins |
| Q1A-DR-3 | Office Update Channel Check | `q1-2027-phase-1/drmm-office-update-channel-check` | v0.1.0 | Find | Read Office update channel |
| Q1A-DR-4 | Alert Storm Triage | `q1-2027-phase-1/drmm-alert-storm-triage` | v0.1.0 | Find | Lift the 50-alert cap per device |
| Q1A-DR-5 | Device Job History Review | `q1-2027-phase-1/drmm-device-job-history-review` | v0.1.0 | Find | Device job history |
| Q1A-DR-6 | Smart Filter Builder | `q1-2027-phase-1/drmm-smart-filter-builder` | v0.1.0 | Find | Create a device filter |
| Q1A-DR-7 | Runaway Process Recovery | `q1-2027-phase-1/drmm-runaway-process-recovery` | v0.1.0 | Fix, through Run Quick Job | none |
| Q1A-DR-8 | Security Agent Recovery | `q1-2027-phase-1/drmm-security-agent-recovery` | v0.1.0 | Fix, through Run Quick Job | none |
| Q1A-TF-1 | Alert-to-Resolution | `q1-2027-phase-1/trifecta-alert-to-resolution` | v0.1.0 | Fix, through Run Quick Job | Autotask to Datto RMM device mapping; Close a ticket |
| Q1A-TF-2 | Ticket-to-Device Resolver | `q1-2027-phase-1/trifecta-ticket-to-device-resolver` | v0.1.0 | Find | Autotask to Datto RMM device mapping |
| Q1A-TF-3 | Alert Enrichment for Tickets | `q1-2027-phase-1/trifecta-alert-enrichment-for-tickets` | v0.1.0 | Find, drafts a ticket write | Autotask to Datto RMM device mapping |
| Q1A-TF-4 | Repeat Alert to Problem Ticket | `q1-2027-phase-1/trifecta-repeat-alert-to-problem-ticket` | v0.1.0 | Find, drafts a ticket write | Device job history; Autotask to Datto RMM device mapping |
| Q1A-TF-5 | Undocumented Device Finder | `q1-2027-phase-1/trifecta-undocumented-device-finder` | v0.1.0 | Find | IT Glue flexible assets |
| Q1A-TF-6 | Ticket Handover Summary | `q1-2027-phase-1/trifecta-ticket-handover-summary` | v0.1.0 | Find | Document content search |

### Scope

**In scope**

* The 17 Skills above.
* Same answer pattern (Source and Reasoning) and the same one-approval rule as Q4.
* Usage metering continues for all Skills.

**Out of scope**

* Q1 2027 Phase 2 Skills (see RMM-31352).
* Any change made without technician approval.
* Final packaging and pricing.

### Tool dependencies requested for Q1 2027 Phase 1

* **Autotask team:** close a ticket; choose internal or customer-facing on a note.
* **IT Glue team:** flexible assets; writes to documents, assets and configurations; document content search.
* **Datto RMM team:** create a filter; read encryption, local admins and Office channel; lift the 50-alert cap per device; device job history.
* **Across products:** Autotask item to Datto RMM device mapping.

These are dependencies, not blockers. The owning teams have not confirmed the timing.

### Solution requirements

| ID | Description | Acceptance criteria | Implements |
| --- | --- | --- | --- |
| SR-2.1 | **Verifiable answers and approved actions** continue from Q4. | Every Skill shows its source. Every action waits for one technician approval and runs through Run Quick Job (Q4-DR-4, RMM-31255 SR-1.8). | BN-1, BN-2 |
| SR-2.2 | **Connected Skills (Trifecta).** The three products work together, for example from alert to resolution. | The six Trifecta Skills combine data from two or more products and record the result on the ticket. | BN-4 |
| SR-2.6 | **Scope pattern.** The six Trifecta Skills work at one scope and hand over to the next. | Each Skill follows the scope pattern in RMM-31255 SR-1.10: it states its scope, answers in the standard layout, ends with "Start with" and "Ask next", and hands over to the next scope with the question and the answer. Alert-to-Resolution fixes the device through Run Quick Job and updates the ticket through the guarded Autotask change path, each with its own approval. | BN-7 |
| SR-2.3 | **More remediations and checks (Datto RMM).** More device fixes after one approval, and new device checks. | The eight Datto RMM Skills use the Phase 1 tools they need (filters, encryption, local admins, Office channel, job history, alert cap). | BN-2, BN-3 |
| SR-2.4 | **Tool dependency tracking.** Each request is visible to product management. | Each Phase 1 tool request has an owner, a status and an agreed quarter before its Skills are committed. | BN-5 |
| SR-2.5 | **Usage metering** continues. | The MCP server records Skill ID, time and success or failure for all 17 Skills. | BN-6 |

### Prerequisites

* Phase 1 tools delivered by the Autotask, IT Glue and Datto RMM teams, or a re-plan of the 14 partial Skills.
* Run Quick Job (Q4-DR-4) released, because the two Fix Skills in Datto RMM (Q1A-DR-7, Q1A-DR-8) and Alert-to-Resolution run through it.
* A test tenant for verification.

### Metric requirements

* Technicians using at least one Skill per week.
* Ratio of approved to dismissed fixes.
* Number of Skills unblocked by delivered tools.

### Technical specifications

Every Skill is a folder in the Skills repository (`skills-dev/`):

* `SKILL.md`: frontmatter (name, description, version, last_updated, stage alpha, execution, compatibility), start-up note, rules, parameters, tools, data gathering, reasoning, Tool status, Scope and hand-over (Trifecta), output template, hand-offs, quit conditions, changelog.
* `references/`: `readme-guide.md`, `known-gaps.md`, `example-output.md`, and `rules.json` (or one rules file per entity) for the counting script; `run-request.md` for Fix Skills.
* `scripts/tally.py`: the shared counting script (copy of `_shared/scripts/tally.py`, v0.1.0). It flags, groups and ranks rows by the rules file, counts a missing value as unknown, and takes run parameters (`--set name=value`) with defaults from the rules file.
* Fix Skills never call `create_job`. They hand a run request for one device to Run Quick Job (Q4-DR-4), which previews and waits for the technician's yes. Ticket changes go through the guarded Autotask change path, one ticket per approval.
* Drafts are generated from specs (`_tools/specs_q1_phase1.py`, `_tools/specs_q1_phase2.py`) with `_tools/skillgen.py`; edit the spec and regenerate rather than editing the generated files.

### Questions

* Do the 14 proposed names match what the product teams and Skill owners want to build?
* Which Skill needs which tool, and which three are ready today?
* Do the product teams confirm Q1 2027?
* What is the capacity per person for the quarter?
