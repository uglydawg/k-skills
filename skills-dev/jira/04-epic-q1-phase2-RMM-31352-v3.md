# Q1 2027 Phase 2: 18 Skills, reports, schedules and write-back

**Parent:** RMM-31254 (50 Skills for Autotask, IT Glue, Datto RMM and the Trifecta)
**Target Launch Quarter:** 2027-Q1 (proposed), Phase 2

---

### Epic outcome

Deliver 18 Skills in Q1 2027 Phase 2: Autotask 4, IT Glue 4, Datto RMM 1, Trifecta 9. Fifteen are partial and 3 need new IT Glue tools. The Skills add reports, scheduled runs and write-back.

The timing is proposed. The owning teams have not yet confirmed it.

### Skills in this Epic

**Name status:** *Confirmed* is in the Skills Roadmap. *Proposed* is a working name for review. **Type:** *Fix* completes an approved action after one technician approval. *Find* reports and recommends only.

| ID | Skill | Product | Type | Main tool dependency | Name status | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| Q1B-AT-1 | Billing Checks | Autotask | Find | Time entry, contract, project, expense | Confirmed | TBD |
| Q1B-AT-2 | SLA Forensics | Autotask | Find | Time entry, contract | Confirmed | TBD |
| Q1B-AT-3 | Contract Usage and Renewal Watch | Autotask | Find | Contract | Proposed | TBD |
| Q1B-AT-4 | Project Margin Check | Autotask | Find | Project, expense | Proposed | TBD |
| Q1B-IT-1 | Password Hygiene Report | IT Glue | Find | Password metadata | Proposed | TBD |
| Q1B-IT-2 | Client Environment Review | IT Glue | Find | Today's tools | Proposed | TBD |
| Q1B-IT-3 | Site Visit Pack | IT Glue | Find | Today's tools | Proposed | TBD |
| Q1B-IT-4 | Stale Document Review | IT Glue | Find | Document content search | Proposed | TBD |
| Q1B-DR-1 | Network Discovery and Unmanaged Device Finder | Datto RMM | Find | Network discovery and AD lists | Proposed | TBD |
| Q1B-TF-1 | QBR Pack Builder | Trifecta | Find | Scheduled runs; several products | Confirmed | TBD |
| Q1B-TF-2 | User Leaver Runbook | Trifecta | Fix | Entra and Microsoft 365 | Confirmed | TBD |
| Q1B-TF-3 | User Joiner Runbook | Trifecta | Fix | Entra and Microsoft 365 | Proposed | TBD |
| Q1B-TF-4 | Scheduled Morning Briefing | Trifecta | Find | Scheduled runs, service credentials, OAuth 2.1 | Proposed | TBD |
| Q1B-TF-5 | Weekly Client Health Report | Trifecta | Find | Scheduled runs, service credentials, OAuth 2.1 | Proposed | TBD |
| Q1B-TF-6 | Cyber Insurance Questionnaire Pack | Trifecta | Find | Several products | Proposed | TBD |
| Q1B-TF-7 | RMM, Directory and Documentation Reconciliation | Trifecta | Find | Network discovery and AD lists | Proposed | TBD |
| Q1B-TF-8 | Entra Account and License Review | Trifecta | Find | Entra and Microsoft 365 | Proposed | TBD |
| Q1B-TF-9 | Contract-to-Device Reconciliation | Trifecta | Find | Contract; device mapping | Proposed | TBD |

Which three Skills need new IT Glue tools is still to be confirmed. Password Hygiene Report (Q1B-IT-1) is the clearest candidate, because it needs password metadata.

### Skill drafts and Tasks (version 3, 23 Nov 2026)

Each Skill below is drafted in the Skills repository and has one Task in this Epic (`50-Skills-Tasks-v3.csv`).

| ID | Skill | Folder | Draft | Kind | Requested tools |
| --- | --- | --- | --- | --- | --- |
| Q1B-AT-1 | Billing Checks | `q1-2027-phase-2/autotask-billing-checks` | v0.1.0 | Find | Time entry, contract, project, expense |
| Q1B-AT-2 | SLA Forensics | `q1-2027-phase-2/autotask-sla-forensics` | v0.1.0 | Find | Time entry, contract |
| Q1B-AT-3 | Contract Usage and Renewal Watch | `q1-2027-phase-2/autotask-contract-usage-and-renewal-watch` | v0.1.0 | Find | Contract |
| Q1B-AT-4 | Project Margin Check | `q1-2027-phase-2/autotask-project-margin-check` | v0.1.0 | Find | Project, expense |
| Q1B-IT-1 | Password Hygiene Report | `q1-2027-phase-2/itglue-password-hygiene-report` | v0.1.0 | Find | Password metadata |
| Q1B-IT-2 | Client Environment Review | `q1-2027-phase-2/itglue-client-environment-review` | v0.1.0 | Find | none |
| Q1B-IT-3 | Site Visit Pack | `q1-2027-phase-2/itglue-site-visit-pack` | v0.1.0 | Find | none |
| Q1B-IT-4 | Stale Document Review | `q1-2027-phase-2/itglue-stale-document-review` | v0.1.0 | Find | Document content search |
| Q1B-DR-1 | Network Discovery and Unmanaged Device Finder | `q1-2027-phase-2/drmm-network-discovery-and-unmanaged-device-finder` | v0.1.0 | Find | Network discovery and AD lists |
| Q1B-TF-1 | QBR Pack Builder | `q1-2027-phase-2/trifecta-qbr-pack-builder` | v0.1.0 | Find | Scheduled runs, service credentials, OAuth 2.1 |
| Q1B-TF-2 | User Leaver Runbook | `q1-2027-phase-2/trifecta-user-leaver-runbook` | v0.1.0 | Fix, through Run Quick Job | Entra ID and Microsoft 365; Password metadata |
| Q1B-TF-3 | User Joiner Runbook | `q1-2027-phase-2/trifecta-user-joiner-runbook` | v0.1.0 | Fix, through Run Quick Job | Entra ID and Microsoft 365; IT Glue writes |
| Q1B-TF-4 | Scheduled Morning Briefing | `q1-2027-phase-2/trifecta-scheduled-morning-briefing` | v0.1.0 | Find | Scheduled runs, service credentials, OAuth 2.1 |
| Q1B-TF-5 | Weekly Client Health Report | `q1-2027-phase-2/trifecta-weekly-client-health-report` | v0.1.0 | Find | Scheduled runs, service credentials, OAuth 2.1 |
| Q1B-TF-6 | Cyber Insurance Questionnaire Pack | `q1-2027-phase-2/trifecta-cyber-insurance-questionnaire-pack` | v0.1.0 | Find | Entra ID and Microsoft 365; Read encryption |
| Q1B-TF-7 | RMM, Directory and Documentation Reconciliation | `q1-2027-phase-2/trifecta-rmm-directory-and-documentation-reconciliation` | v0.1.0 | Find | Network discovery and AD lists |
| Q1B-TF-8 | Entra Account and License Review | `q1-2027-phase-2/trifecta-entra-account-and-license-review` | v0.1.0 | Find | Entra ID and Microsoft 365 |
| Q1B-TF-9 | Contract-to-Device Reconciliation | `q1-2027-phase-2/trifecta-contract-to-device-reconciliation` | v0.1.0 | Find | Contract; Autotask to Datto RMM device mapping |

### Scope

**In scope**

* The 18 Skills above.
* Same answer pattern (Source and Reasoning) and the same one-approval rule as Q4.
* Usage metering continues for all Skills.

**Out of scope**

* Skills in Q4 2026 (RMM-31255) and Q1 2027 Phase 1 (RMM-31351).
* Any change made without technician approval.
* Final packaging and pricing.

### Tool dependencies requested for Phase 2 (Q1 2027)

* **Autotask team:** time entry, contract, project and expense.
* **IT Glue team:** password metadata.
* **Datto RMM team:** network discovery and Active Directory lists.
* **Across products:** scheduled runs, service credentials and OAuth 2.1; Entra and Microsoft 365 beyond the three servers.

These are dependencies, not blockers. The owning teams have not confirmed the timing.

### For decision

Four write-back Skills (two IT Glue, two Autotask) sit outside the 50 and wait on write tools from those teams.

### Solution requirements

| ID | Description | Acceptance criteria | Implements |
| --- | --- | --- | --- |
| SR-3.1 | **Verifiable answers and approved actions** continue. | Every Skill shows its source. Every action waits for one technician approval. Any action on a device runs through Run Quick Job (Q4-DR-4, RMM-31255 SR-1.8). | BN-1, BN-2 |
| SR-3.2 | **Complex Trifecta workflows.** Multi-product runbooks and packs, for example QBR Pack Builder and User Leaver Runbook. | The nine Trifecta Skills combine data across the products and produce a result a technician can review and approve. | BN-4 |
| SR-3.3 | **Reports and schedules.** Skills run on a schedule and produce reports. | Scheduled runs use a service credential, and results are recorded. Scheduled runs read and report only; they never act. Depends on scheduled runs, service credentials and OAuth 2.1. | BN-3 |
| SR-3.4 | **Billing and SLA Skills (Autotask).** Checks on time, contracts, projects and expenses, and SLA forensics. | The four Autotask Skills use the Phase 2 Autotask tools. | BN-3 |
| SR-3.5 | **Tool dependency tracking.** Each request is visible to product management. | Each Phase 2 tool request has an owner, a status and an agreed quarter before its Skills are committed. The three Skills that need new IT Glue tools are flagged. | BN-5 |
| SR-3.6 | **Usage metering** continues. | The MCP server records Skill ID, time and success or failure for all 18 Skills. | BN-6 |
| SR-3.7 | **Scope pattern.** The nine Trifecta Skills work at one scope and hand over to the next. | Each Skill follows the scope pattern in RMM-31255 SR-1.10. The User Leaver and User Joiner Runbooks work at one-user scope: they need their own approval design for Entra and Microsoft 365 actions, to settle before build. | BN-7 |

### Prerequisites

* Phase 2 tools delivered by the product teams, or a re-plan of the affected Skills.
* Service credentials and OAuth 2.1 for scheduled runs.
* Decisions on approval and audit (where each run is recorded, who is the actor, what happens on failure) and on packaging.

### Metric requirements

* Technicians using at least one Skill per week.
* Ratio of approved to dismissed fixes.
* Number of scheduled runs completed without technician rework.

### Technical specifications

Every Skill is a folder in the Skills repository (`skills-dev/`):

* `SKILL.md`: frontmatter (name, description, version, last_updated, stage alpha, execution, compatibility), start-up note, rules, parameters, tools, data gathering, reasoning, Tool status, Scope and hand-over (Trifecta), output template, hand-offs, quit conditions, changelog.
* `references/`: `readme-guide.md`, `known-gaps.md`, `example-output.md`, and `rules.json` (or one rules file per entity) for the counting script; `run-request.md` for Fix Skills.
* `scripts/tally.py`: the shared counting script (copy of `_shared/scripts/tally.py`, v0.1.0). It flags, groups and ranks rows by the rules file, counts a missing value as unknown, and takes run parameters (`--set name=value`) with defaults from the rules file.
* Fix Skills never call `create_job`. They hand a run request for one device to Run Quick Job (Q4-DR-4), which previews and waits for the technician's yes. Ticket changes go through the guarded Autotask change path, one ticket per approval.
* Drafts are generated from specs (`_tools/specs_q1_phase1.py`, `_tools/specs_q1_phase2.py`) with `_tools/skillgen.py`; edit the spec and regenerate rather than editing the generated files.

### Questions

* Do the 14 proposed names match what the product teams and Skill owners want to build?
* Which Skill needs which tool?
* Do the product teams confirm Q1 2027 for Phase 2?
* Who owns the three Skills that need new IT Glue tools?
* Decision on the four write-back Skills outside the 50.
