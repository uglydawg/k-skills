# Tasks for RMM-31352: one per Skill (18)

Version 3, 23 Nov 2026. Paste each card into a Task under the Epic, or import `50-Skills-Tasks-v3.csv`.

#### Q1B-AT-1 Billing Checks
**Epic:** RMM-31352 · **Product:** Autotask · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `q1-2027-phase-2/autotask-billing-checks` · **Draft:** v0.1.0 alpha

**What it does.** Checks Autotask time entries, charges and expenses before invoicing for entries that will bill wrongly or not at all.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Time entry, contract, project, expense: Requested from the Autotask team for the official server. Until then: Uses the autotask-mcp tools where listed; otherwise stops and says which read is missing.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given Time entry, contract, project, expense is not available, when the Skill runs, then it does what its Tool status says (Uses the autotask-mcp tools where listed; otherwise stops and says which read is missing) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-AT-2 SLA Forensics
**Epic:** RMM-31352 · **Product:** Autotask · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `q1-2027-phase-2/autotask-sla-forensics` · **Draft:** v0.1.0 alpha

**What it does.** Explains SLA misses on Autotask tickets: which target was missed, by how much, and what the ticket history shows happened.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Time entry, contract: Requested from the Autotask team for the official server. Until then: Uses the autotask-mcp tools where listed.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given Time entry, contract is not available, when the Skill runs, then it does what its Tool status says (Uses the autotask-mcp tools where listed) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-AT-3 Contract Usage and Renewal Watch
**Epic:** RMM-31352 · **Product:** Autotask · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/autotask-contract-usage-and-renewal-watch` · **Draft:** v0.1.0 alpha

**What it does.** Watches Autotask contracts for block hours running out, overages and renewals coming up.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Contract: Requested from the Autotask team for the official server. Until then: Uses the autotask-mcp tools where listed.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given Contract is not available, when the Skill runs, then it does what its Tool status says (Uses the autotask-mcp tools where listed) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-AT-4 Project Margin Check
**Epic:** RMM-31352 · **Product:** Autotask · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/autotask-project-margin-check` · **Draft:** v0.1.0 alpha

**What it does.** Checks Autotask projects for hours over estimate, expenses over budget, overdue tasks and margin below the MSP's floor.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Project, expense: Requested from the Autotask team for the official server. Until then: Uses the autotask-mcp tools where listed.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given Project, expense is not available, when the Skill runs, then it does what its Tool status says (Uses the autotask-mcp tools where listed) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-IT-1 Password Hygiene Report
**Epic:** RMM-31352 · **Product:** IT Glue · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/itglue-password-hygiene-report` · **Draft:** v0.1.0 alpha

**What it does.** Reports password hygiene in IT Glue from metadata only: age since the last update, missing rotation, no linked resource; it never opens a password.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Password metadata: Requested from the IT Glue team. Until then: Stops if only value-returning tools exist.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given Password metadata is not available, when the Skill runs, then it does what its Tool status says (Stops if only value-returning tools exist) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-IT-2 Client Environment Review
**Epic:** RMM-31352 · **Product:** IT Glue · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/itglue-client-environment-review` · **Draft:** v0.1.0 alpha

**What it does.** Reviews one client's environment in IT Glue: configurations by type, warranty, staleness, contacts and documents, with the gaps ranked.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-IT-3 Site Visit Pack
**Epic:** RMM-31352 · **Product:** IT Glue · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/itglue-site-visit-pack` · **Draft:** v0.1.0 alpha

**What it does.** Builds a site visit pack for one client location from IT Glue: the equipment there, contacts, location details and the documents to bring.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-IT-4 Stale Document Review
**Epic:** RMM-31352 · **Product:** IT Glue · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/itglue-stale-document-review` · **Draft:** v0.1.0 alpha

**What it does.** Finds IT Glue documents that are out of date, ranked by age and by whether they describe something that has changed.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Document content search: Requested from the IT Glue team. Until then: Mentions of retired configurations counted as not known.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given Document content search is not available, when the Skill runs, then it does what its Tool status says (Mentions of retired configurations counted as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-DR-1 Network Discovery and Unmanaged Device Finder
**Epic:** RMM-31352 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/drmm-network-discovery-and-unmanaged-device-finder` · **Draft:** v0.1.0 alpha

**What it does.** Finds devices that network discovery or Active Directory sees but Datto RMM does not manage, per site.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Network discovery and AD lists: Requested from the Datto RMM team. Until then: Unmanaged computers counted as not known.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given Network discovery and AD lists is not available, when the Skill runs, then it does what its Tool status says (Unmanaged computers counted as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-1 QBR Pack Builder
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `q1-2027-phase-2/trifecta-qbr-pack-builder` · **Draft:** v0.1.0 alpha

**What it does.** Builds a quarterly business review pack for one client from Datto RMM device health, Autotask tickets and SLA, and IT Glue documentation.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Scheduled runs, service credentials, OAuth 2.1: Requested across products. Until then: Runs on demand when the user asks; nothing is scheduled.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Scheduled runs, service credentials, OAuth 2.1 is not available, when the Skill runs, then it does what its Tool status says (Runs on demand when the user asks; nothing is scheduled) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-2 User Leaver Runbook
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Fix · **Name status:** Confirmed · **Skill folder:** `q1-2027-phase-2/trifecta-user-leaver-runbook` · **Draft:** v0.1.0 alpha

**What it does.** Runs the leaver checklist for one user across Datto RMM, Autotask and IT Glue, and Microsoft 365 when connected: what the user has, what to remove, and the device steps.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Entra ID and Microsoft 365: Requested across products (beyond the three servers). Until then: Lists the Microsoft 365 steps for the technician to do by hand; account and licence fields counted as not known.
- Password metadata: Requested from the IT Glue team. Until then: Credentials not listed.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given a fix is proposed, when it is handed over, then it is a run request for one device to `drmm-run-quick-job`, and nothing runs before the technician's yes
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Entra ID and Microsoft 365 is not available, when the Skill runs, then it does what its Tool status says (Lists the Microsoft 365 steps for the technician to do by hand; account and licence fields counted as not known) and names the gap in the Coverage line
- Given Password metadata is not available, when the Skill runs, then it does what its Tool status says (Credentials not listed) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-3 User Joiner Runbook
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Fix · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/trifecta-user-joiner-runbook` · **Draft:** v0.1.0 alpha

**What it does.** Prepares the joiner checklist for one new user across the products: a device to assign, device preparation steps, records to create and the Microsoft 365 steps.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Entra ID and Microsoft 365: Requested across products (beyond the three servers). Until then: Lists the Microsoft 365 steps for the technician to do by hand; account and licence fields counted as not known.
- IT Glue writes: Requested from the IT Glue team. Until then: Contact records shown as drafts.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given a fix is proposed, when it is handed over, then it is a run request for one device to `drmm-run-quick-job`, and nothing runs before the technician's yes
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Entra ID and Microsoft 365 is not available, when the Skill runs, then it does what its Tool status says (Lists the Microsoft 365 steps for the technician to do by hand; account and licence fields counted as not known) and names the gap in the Coverage line
- Given IT Glue writes is not available, when the Skill runs, then it does what its Tool status says (Contact records shown as drafts) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-4 Scheduled Morning Briefing
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/trifecta-scheduled-morning-briefing` · **Draft:** v0.1.0 alpha

**What it does.** Builds a morning briefing across all clients from Datto RMM alerts, Autotask tickets and IT Glue: what broke overnight, what is about to breach, and what to start with.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Scheduled runs, service credentials, OAuth 2.1: Requested across products. Until then: Runs on demand when the user asks; nothing is scheduled.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Scheduled runs, service credentials, OAuth 2.1 is not available, when the Skill runs, then it does what its Tool status says (Runs on demand when the user asks; nothing is scheduled) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-5 Weekly Client Health Report
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/trifecta-weekly-client-health-report` · **Draft:** v0.1.0 alpha

**What it does.** Scores each client's week across Datto RMM device health, Autotask service and IT Glue documentation, with the reasons for each score.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Scheduled runs, service credentials, OAuth 2.1: Requested across products. Until then: Runs on demand when the user asks; nothing is scheduled.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Scheduled runs, service credentials, OAuth 2.1 is not available, when the Skill runs, then it does what its Tool status says (Runs on demand when the user asks; nothing is scheduled) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-6 Cyber Insurance Questionnaire Pack
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/trifecta-cyber-insurance-questionnaire-pack` · **Draft:** v0.1.0 alpha

**What it does.** Prepares evidence for one client's cyber insurance questionnaire from Datto RMM, Autotask and IT Glue: antivirus and EDR, patching, encryption, admin rights, backups and documented plans, each with its source.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Entra ID and Microsoft 365: Requested across products (beyond the three servers). Until then: Lists the Microsoft 365 steps for the technician to do by hand; account and licence fields counted as not known.
- Read encryption: Requested from the Datto RMM team. Until then: Encryption counted as not known.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Entra ID and Microsoft 365 is not available, when the Skill runs, then it does what its Tool status says (Lists the Microsoft 365 steps for the technician to do by hand; account and licence fields counted as not known) and names the gap in the Coverage line
- Given Read encryption is not available, when the Skill runs, then it does what its Tool status says (Encryption counted as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-7 RMM, Directory and Documentation Reconciliation
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/trifecta-rmm-directory-and-documentation-reconciliation` · **Draft:** v0.1.0 alpha

**What it does.** Reconciles one client's devices across Datto RMM, Active Directory and IT Glue, and lists what each one is missing.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Network discovery and AD lists: Requested from the Datto RMM team. Until then: Active Directory counted as not known.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Network discovery and AD lists is not available, when the Skill runs, then it does what its Tool status says (Active Directory counted as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-8 Entra Account and License Review
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/trifecta-entra-account-and-license-review` · **Draft:** v0.1.0 alpha

**What it does.** Reviews one client's Entra ID accounts and Microsoft 365 licences against the people in Autotask and IT Glue and the users seen on Datto RMM devices.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Entra ID and Microsoft 365: Requested across products (beyond the three servers). Until then: Lists the Microsoft 365 steps for the technician to do by hand; account and licence fields counted as not known.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Entra ID and Microsoft 365 is not available, when the Skill runs, then it does what its Tool status says (Lists the Microsoft 365 steps for the technician to do by hand; account and licence fields counted as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1B-TF-9 Contract-to-Device Reconciliation
**Epic:** RMM-31352 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-2/trifecta-contract-to-device-reconciliation` · **Draft:** v0.1.0 alpha

**What it does.** Compares the devices each client is billed for in Autotask contracts with the devices Datto RMM manages, per client.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Contract: Requested from the Autotask team. Until then: Uses the autotask-mcp tools where listed.
- Autotask to Datto RMM device mapping: Requested across products. Until then: Matches by autotaskCompanyId on sites.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
3. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
4. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Contract is not available, when the Skill runs, then it does what its Tool status says (Uses the autotask-mcp tools where listed) and names the gap in the Coverage line
- Given Autotask to Datto RMM device mapping is not available, when the Skill runs, then it does what its Tool status says (Matches by autotaskCompanyId on sites) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure
