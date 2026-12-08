# 50 Skills for Autotask, IT Glue, Datto RMM and the Trifecta

**Child Epics:** RMM-31255 (Q4 2026), RMM-31351 (Q1 2027 Phase 1), RMM-31352 (Q1 2027 Phase 2)
**Target Launch Quarter:** 2027-Q1

---

### Feature Definition

Give MSP L1 and L2 technicians 50 Skills on the Autotask, IT Glue, Datto RMM and Trifecta MCP servers. Skills answer daily service-desk questions in plain language, with the source shown, and complete approved fixes with one technician approval. The roadmap is ranked for L1 and L2 daily work.

**Name and count.** The Initiative stays at 50 Skills. 49 are named below. Print Spooler Reset (Q4-DR-6) was folded into the Device Troubleshooter on 18 Nov 2026, which left one slot open. That slot is to be backfilled with one more Skill; its name, product and release are not decided yet.

Every action runs through one shared Quick Job path, and the Trifecta Skills work at one scope (all clients, one client, one user or one device) and hand over from one scope to the next, so a technician works the same way in every Skill.

Q4 2026 runs on tools that exist today. Q1 2027 Phase 1 and Phase 2 depend on tools from the product teams, and the timing for those is proposed until the owning teams confirm it.

### Business Needs

* **BN-1:** Technicians get plain-language answers with verifiable sources.
* **BN-2:** Technicians complete "Quick Job" fixes (for example a restart) only after explicit approval. Every fix shows the exact run on one device and waits for one technician approval.
* **BN-3:** The 50 Skills ship in three releases (Q4 2026, Q1 2027 Phase 1, Q1 2027 Phase 2), and every release covers all four areas (Autotask, IT Glue, Datto RMM, Trifecta), so each product sees value early. Covering all four areas in each release is a deliberate rule, so some lower-ranked Skills ship before higher-ranked ones.
* **BN-4:** Trifecta Skills bridge the products, for example from an alert to a remediated and documented ticket.
* **BN-5:** Product management can see which tools the Skills depend on, who owns each request and when it is expected.
* **BN-6:** Product management can decide from usage data, metered per Skill on the MCP server side.
* **BN-7:** Technicians work the same way in every Trifecta Skill: a question at the right scope (all clients, one client, one user or one device), the same answer layout, and a hand-over to the next scope that keeps the question and the answer.

### Success Criteria

* **SC-1:** Release 14 Q4 2026 Skills as early alpha by year-end.
* **SC-2:** Release 35 Skills in Q1 2027 in two Phases (17 in Phase 1, 18 in Phase 2), contingent on tool availability.
* **SC-3:** Every Skill uses the standard answer pattern (Source and Reasoning). Every Skill that takes an action requires technician approval.
* **SC-4:** All 15 tool requests have an owner, a status and an agreed quarter before the Skills that depend on them are committed.
* **SC-5:** Usage can be reported per Skill through MCP server metering.
* **SC-6:** Every Skill that runs something on a device uses the Quick Job path (one device, one approval). Every Trifecta Skill states its scope and follows the scope pattern.

### Skills per product and release

|  | Autotask | IT Glue | Datto RMM | Trifecta | Total | Readiness |
| --- | --- | --- | --- | --- | --- | --- |
| Q4 2026 (RMM-31255) | 3 | 2 | 8 | 1 | 14 | 14 ready on today's tools |
| Q1 2027 Phase 1 (RMM-31351) | 2 | 1 | 8 | 6 | 17 | 3 ready, 14 partial |
| Q1 2027 Phase 2 (RMM-31352) | 4 | 4 | 1 | 9 | 18 | 15 partial, 3 need new tools (IT Glue) |
| **Named** | **9** | **7** | **17** | **16** | **49** |  |
| Open slot, to backfill | - | - | - | - | 1 | Not decided yet |
| **Initiative total** |  |  |  |  | **50** |  |

### Complete list of the 49 named Skills (one slot open)

**Name status:** *Confirmed* means the name is in the Skills Roadmap. *Proposed* means a working name for review, based on the product mix, the tool requests and the Epic scope. Proposed names can change without changing the counts above. 18 are confirmed and 31 are proposed.

**Type:** *Fix* means the Skill can complete an approved fix after one technician approval. *Find* means it reports and recommends only.

#### Q4 2026 (14 Skills, RMM-31255)

| ID | Skill | Product | Type | Name status |
| --- | --- | --- | --- | --- |
| Q4-AT-1 | Ticket Triage and Routing | Autotask | Find | Confirmed |
| Q4-AT-2 | Stale and Waiting Ticket Sweep | Autotask | Find | Confirmed |
| Q4-AT-3 | Repeat Contact and Duplicate Ticket Finder | Autotask | Find | Confirmed |
| Q4-IT-1 | Documentation Coverage League | IT Glue | Find | Confirmed |
| Q4-IT-2 | Configuration Hygiene | IT Glue | Find | Confirmed |
| Q4-DR-1 | Disk Space Rescue and Forecast | Datto RMM | Fix | Confirmed |
| Q4-DR-2 | Patch Failure Recovery | Datto RMM | Fix | Confirmed |
| Q4-DR-3 | Reboot Debt Finder | Datto RMM | Fix | Confirmed |
| Q4-DR-4 | Run Quick Job | Datto RMM | Fix | Confirmed |
| Q4-DR-5 | Device Troubleshooter | Datto RMM | Fix | Confirmed |
| Q4-DR-7 | Morning Operations Pulse | Datto RMM | Find | Proposed |
| Q4-DR-8 | Alert Noise Review | Datto RMM | Find | Proposed |
| Q4-DR-9 | Stale and Ghost Device Finder | Datto RMM | Find | Proposed |
| Q4-TF-1 | Close-out Sweep | Trifecta | Find | Confirmed |

#### Q1 2027 Phase 1 (17 Skills, RMM-31351)

| ID | Skill | Product | Type | Main tool dependency | Name status |
| --- | --- | --- | --- | --- | --- |
| Q1A-AT-1 | Customer Reply Drafting | Autotask | Find | Internal or customer-facing note | Confirmed |
| Q1A-AT-2 | Resolution Note Writer | Autotask | Find | Close a ticket; note visibility | Proposed |
| Q1A-IT-1 | Runbook Finder | IT Glue | Find | Document content search | Proposed |
| Q1A-DR-1 | Encryption Coverage | Datto RMM | Find | Read encryption | Confirmed |
| Q1A-DR-2 | Local Admin Audit | Datto RMM | Find | Read local admins | Proposed |
| Q1A-DR-3 | Office Update Channel Check | Datto RMM | Find | Read Office channel | Proposed |
| Q1A-DR-4 | Alert Storm Triage | Datto RMM | Find | Lift the 50-alert cap | Proposed |
| Q1A-DR-5 | Device Job History Review | Datto RMM | Find | Device job history | Proposed |
| Q1A-DR-6 | Smart Filter Builder | Datto RMM | Find | Create a filter | Proposed |
| Q1A-DR-7 | Runaway Process Recovery | Datto RMM | Fix | Today's tools | Proposed |
| Q1A-DR-8 | Security Agent Recovery | Datto RMM | Fix | Today's tools | Proposed |
| Q1A-TF-1 | Alert-to-Resolution | Trifecta | Fix | Autotask to Datto RMM device mapping; close a ticket | Confirmed |
| Q1A-TF-2 | Ticket-to-Device Resolver | Trifecta | Find | Autotask to Datto RMM device mapping | Proposed |
| Q1A-TF-3 | Alert Enrichment for Tickets | Trifecta | Find | Autotask to Datto RMM device mapping | Proposed |
| Q1A-TF-4 | Repeat Alert to Problem Ticket | Trifecta | Find | Device mapping; device job history | Proposed |
| Q1A-TF-5 | Undocumented Device Finder | Trifecta | Find | IT Glue flexible assets | Proposed |
| Q1A-TF-6 | Ticket Handover Summary | Trifecta | Find | Document content search | Proposed |

#### Q1 2027 Phase 2 (18 Skills, RMM-31352)

| ID | Skill | Product | Type | Main tool dependency | Name status |
| --- | --- | --- | --- | --- | --- |
| Q1B-AT-1 | Billing Checks | Autotask | Find | Time entry, contract, project, expense | Confirmed |
| Q1B-AT-2 | SLA Forensics | Autotask | Find | Time entry, contract | Confirmed |
| Q1B-AT-3 | Contract Usage and Renewal Watch | Autotask | Find | Contract | Proposed |
| Q1B-AT-4 | Project Margin Check | Autotask | Find | Project, expense | Proposed |
| Q1B-IT-1 | Password Hygiene Report | IT Glue | Find | Password metadata | Proposed |
| Q1B-IT-2 | Client Environment Review | IT Glue | Find | Today's tools | Proposed |
| Q1B-IT-3 | Site Visit Pack | IT Glue | Find | Today's tools | Proposed |
| Q1B-IT-4 | Stale Document Review | IT Glue | Find | Document content search | Proposed |
| Q1B-DR-1 | Network Discovery and Unmanaged Device Finder | Datto RMM | Find | Network discovery and AD lists | Proposed |
| Q1B-TF-1 | QBR Pack Builder | Trifecta | Find | Scheduled runs; several products | Confirmed |
| Q1B-TF-2 | User Leaver Runbook | Trifecta | Fix | Entra and Microsoft 365 | Confirmed |
| Q1B-TF-3 | User Joiner Runbook | Trifecta | Fix | Entra and Microsoft 365 | Proposed |
| Q1B-TF-4 | Scheduled Morning Briefing | Trifecta | Find | Scheduled runs, service credentials, OAuth 2.1 | Proposed |
| Q1B-TF-5 | Weekly Client Health Report | Trifecta | Find | Scheduled runs, service credentials, OAuth 2.1 | Proposed |
| Q1B-TF-6 | Cyber Insurance Questionnaire Pack | Trifecta | Find | Several products | Proposed |
| Q1B-TF-7 | RMM, Directory and Documentation Reconciliation | Trifecta | Find | Network discovery and AD lists | Proposed |
| Q1B-TF-8 | Entra Account and License Review | Trifecta | Find | Entra and Microsoft 365 | Proposed |
| Q1B-TF-9 | Contract-to-Device Reconciliation | Trifecta | Find | Contract; device mapping | Proposed |

### Skill drafts and Tasks (version 3, 23 Nov 2026)

Every named Skill now exists as a draft (v0.1.0 or later, stage alpha) in the Skills repository, with one Jira Task per Skill under its Epic (49 Tasks). The 35 Q1 2027 drafts share one counting script (`_shared/scripts/tally.py`) and a rules file per Skill, so every count, ranking and total comes from code, and a value the tools do not return is reported as not known, never as zero. Each Q1 draft has a Tool status section: what it needs, whether that exists today, and what the Skill does until it does. No draft calls a tool the connector does not list.

| Release | Skills drafted | Tasks | Fix | Find | Waiting on requested tools |
| --- | --- | --- | --- | --- | --- |
| Q4 2026 (RMM-31255) | 14 | 14 | 5 | 9 | 0 |
| Q1 2027 Phase 1 (RMM-31351) | 17 | 17 | 3 | 14 | 15 |
| Q1 2027 Phase 2 (RMM-31352) | 18 | 18 | 2 | 16 | 16 |

The open fiftieth slot has no draft and no Task until it is chosen.

### Roadmap highlights

* **Q4 2026 (14):** ticket triage and cleanup, documentation coverage, Datto RMM device health with five approved fixes through one Quick Job path (Run Quick Job and the Device Troubleshooter are the foundation), and one Trifecta Skill, Close-out Sweep, that sets the scope pattern. Examples: Ticket Triage and Routing, Documentation Coverage League, Reboot Debt Finder.
* **Q1 2027 Phase 1 (17):** connects the three products and adds more remediations. Examples: Customer Reply Drafting, Encryption Coverage, Alert-to-Resolution.
* **Q1 2027 Phase 2 (18):** reports, schedules and write-back. Examples: Billing Checks, SLA Forensics, QBR Pack Builder, User Leaver Runbook.

### Tool requests (15)

The phase requested is Q1 2027 Phase 1 unless marked Phase 2.

* **Autotask team (3):** close a ticket; choose internal or customer-facing on a note; time entry, contract, project and expense (Phase 2).
* **IT Glue team (4):** flexible assets; writes to documents, assets and configurations; document content search; password metadata (Phase 2).
* **Datto RMM team (5):** create a filter; read encryption, local admins and Office channel; lift the 50-alert cap per device; device job history; network discovery and AD lists (Phase 2).
* **Across products (3):** Autotask item to Datto RMM device mapping; scheduled runs, service credentials and OAuth 2.1 (Phase 2); Entra and Microsoft 365 beyond the three servers (Phase 2).

These are dependencies, not blockers. The owning teams have not yet confirmed the timing, so Q1 2027 is proposed.

### Outside the 50

Four write-back Skills (two IT Glue, two Autotask) wait on write tools from those teams. For decision.

### Key Risks & Dependencies

* **Capacity:** effort in days per Skill, and capacity per person per quarter, are not confirmed. Q4 holds 14 Skills for two new colleagues, and three Skills have no owner yet.
* **Tool dependencies:** 14 of the 17 Q1 Phase 1 Skills and all 18 Q1 Phase 2 Skills depend on tools from the Autotask, IT Glue and Datto RMM teams, for example "Close a ticket" and flexible assets.
* **Skill names:** 31 of the 49 named Skills are proposed and need review by the Skill owners and product teams.
* **Approval depends on the chat:** the Datto RMM MCP server does not yet ask the technician directly when a job is created or record who approved it. The activity log shows the job and the API user. Run Quick Job is the one place to settle this.
* **Testing:** all 49 named Skills are drafted as very early alpha (14 Q4, 17 Q1 Phase 1, 18 Q1 Phase 2). None has run against a live tenant yet; a run on the test tenant is the first acceptance test in each Skill's Task.
* **Possible overlap:** earlier Datto RMM Skills work (RMM-30275, RMM-30276, RMM-30277) and Trifecta MCP Server Skills (RMM-30278). To be reconciled with these Epics, especially the proposed Q4 Datto RMM names.
* **Overlap with Kaseya products:** Ticket Triage and Routing should hand off to or extend Kaseya's Ticket Triage Digital Specialist. Documentation Coverage League touches Kaseya Assist gap detection planned for Q4 2026.

### Open Questions

* **Skill names:** review and confirm the 31 proposed names, and which Skills are Fix and which are Find.
* **Capacity:** effort in days per Skill, per person per quarter, and owners for the three unowned Skills.
* **Tool dependencies:** an owner, status and agreed quarter for each of the 15 requests.
* **Approval and audit:** where each run is recorded, who is named as the actor, and what happens on a failed run. To agree with the MCP team. Run Quick Job (Q4-DR-4) is the single place where this is built, so it is settled once.
* **Packaging:** free, bundled or paid, and how Skills relate to K365 Endpoint and other Datto RMM automation.
* **Support and measures:** support model and success measures for a public alpha. Usage is metered on the MCP server side.
* **Write-back Skills:** decision on the four Skills outside the 50.

### Related issues and source

* Possible overlap, not yet reconciled: RMM-30275, RMM-30276, RMM-30277 (Datto RMM MCP Server Skills) and RMM-30278 (Trifecta MCP Server Skills).
* Behaviour reference for the scope pattern: the AI Ribbon (Global, Site, Device and User Assistants, with approval only at device level).
* Source: Skills Roadmap artifact, https://claude.ai/artifact/KKXB3LXwHsErp1ZvwMy2yP
