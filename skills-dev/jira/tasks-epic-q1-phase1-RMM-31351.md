# Tasks for RMM-31351: one per Skill (17)

Version 3, 23 Nov 2026. Paste each card into a Task under the Epic, or import `50-Skills-Tasks-v3.csv`.

#### Q1A-AT-1 Customer Reply Drafting
**Epic:** RMM-31351 · **Product:** Autotask · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `q1-2027-phase-1/autotask-customer-reply-drafting` · **Draft:** v0.1.0 alpha

**What it does.** Drafts customer replies for Autotask tickets that are waiting on the MSP, from the ticket, its notes and the contact.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Customer-facing note visibility: Requested from the Autotask team. Until then: Drafts only; posted as internal notes through autotask-guarded-changes, or copied by the technician.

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
- Given a draft, when the technician has not approved the exact text and ticket, then nothing is written to Autotask
- Given Customer-facing note visibility is not available, when the Skill runs, then it does what its Tool status says (Drafts only; posted as internal notes through autotask-guarded-changes, or copied by the technician) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-AT-2 Resolution Note Writer
**Epic:** RMM-31351 · **Product:** Autotask · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/autotask-resolution-note-writer` · **Draft:** v0.1.0 alpha

**What it does.** Writes resolution notes for Autotask tickets that are done or ready to close, from the notes, time entries and the ticket history.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Close a ticket; note visibility: Requested from the Autotask team. Until then: Drafts the note; the technician posts it through autotask-guarded-changes and closes the ticket in Autotask.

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
- Given a draft, when the technician has not approved the exact text and ticket, then nothing is written to Autotask
- Given Close a ticket; note visibility is not available, when the Skill runs, then it does what its Tool status says (Drafts the note; the technician posts it through autotask-guarded-changes and closes the ticket in Autotask) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-IT-1 Runbook Finder
**Epic:** RMM-31351 · **Product:** IT Glue · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/itglue-runbook-finder` · **Draft:** v0.1.0 alpha

**What it does.** Finds the IT Glue runbooks, documents and flexible assets that match a technician's task for one organisation, ranked by match and freshness.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Document content search: Requested from the IT Glue team. Until then: Title match only; content matches counted as not known.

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
- Given Document content search is not available, when the Skill runs, then it does what its Tool status says (Title match only; content matches counted as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-DR-1 Encryption Coverage
**Epic:** RMM-31351 · **Product:** Datto RMM · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `q1-2027-phase-1/drmm-encryption-coverage` · **Draft:** v0.1.0 alpha

**What it does.** Reports disk encryption coverage across Datto RMM devices, laptops and servers first.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Read encryption state: Requested from the Datto RMM team. Until then: Reads the UDF named in `encryption_udf`; without it, reports every device as not known.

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
- Given Read encryption state is not available, when the Skill runs, then it does what its Tool status says (Reads the UDF named in `encryption_udf`; without it, reports every device as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-DR-2 Local Admin Audit
**Epic:** RMM-31351 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/drmm-local-admin-audit` · **Draft:** v0.1.0 alpha

**What it does.** Audits local administrator accounts on Datto RMM devices against an allowed list.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Read local admins: Requested from the Datto RMM team. Until then: Reads the UDF in `admins_udf`; without it, not known.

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
- Given Read local admins is not available, when the Skill runs, then it does what its Tool status says (Reads the UDF in `admins_udf`; without it, not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-DR-3 Office Update Channel Check
**Epic:** RMM-31351 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/drmm-office-update-channel-check` · **Draft:** v0.1.0 alpha

**What it does.** Checks the Microsoft 365 Apps update channel and build on Datto RMM devices against the MSP's chosen channel and a minimum build.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Read Office update channel: Requested from the Datto RMM team. Until then: Checks the build only; channel counted as not known.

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
- Given Read Office update channel is not available, when the Skill runs, then it does what its Tool status says (Checks the build only; channel counted as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-DR-4 Alert Storm Triage
**Epic:** RMM-31351 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/drmm-alert-storm-triage` · **Draft:** v0.1.0 alpha

**What it does.** Finds alert storms: devices and sites with a burst of alerts in a short window, grouped by monitor, with the driver named.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Lift the 50-alert cap per device: Requested from the Datto RMM team. Until then: Counts at the cap are reported as at least 50.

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
- Given Lift the 50-alert cap per device is not available, when the Skill runs, then it does what its Tool status says (Counts at the cap are reported as at least 50) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-DR-5 Device Job History Review
**Epic:** RMM-31351 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/drmm-device-job-history-review` · **Draft:** v0.1.0 alpha

**What it does.** Reviews the jobs and Components run on one Datto RMM device: what ran, when, who started it, and which failed or returned nothing.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Device job history: Requested from the Datto RMM team. Until then: Filters the account-wide activity log to the device; says when it returns few entries.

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
- Given Device job history is not available, when the Skill runs, then it does what its Tool status says (Filters the account-wide activity log to the device; says when it returns few entries) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-DR-6 Smart Filter Builder
**Epic:** RMM-31351 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/drmm-smart-filter-builder` · **Draft:** v0.1.0 alpha

**What it does.** Turns a plain-language description into Datto RMM device filter criteria, shows the criteria and the devices that match, and prepares the filter to save.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Create a device filter: Requested from the Datto RMM team. Until then: Shows the criteria to enter in the console.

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
- Given Create a device filter is not available, when the Skill runs, then it does what its Tool status says (Shows the criteria to enter in the console) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-DR-7 Runaway Process Recovery
**Epic:** RMM-31351 · **Product:** Datto RMM · **Type:** Fix · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/drmm-runaway-process-recovery` · **Draft:** v0.1.0 alpha

**What it does.** Finds Datto RMM devices with a runaway process (sustained CPU or memory alerts, process monitors) and prepares a fix per device.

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
- Given a fix is proposed, when it is handed over, then it is a run request for one device to `drmm-run-quick-job`, and nothing runs before the technician's yes
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-DR-8 Security Agent Recovery
**Epic:** RMM-31351 · **Product:** Datto RMM · **Type:** Fix · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/drmm-security-agent-recovery` · **Draft:** v0.1.0 alpha

**What it does.** Finds Datto RMM devices whose antivirus or EDR agent is not running, out of date or missing, and prepares a repair per device.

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
- Given a fix is proposed, when it is handed over, then it is a run request for one device to `drmm-run-quick-job`, and nothing runs before the technician's yes
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-TF-1 Alert-to-Resolution
**Epic:** RMM-31351 · **Product:** Trifecta · **Type:** Fix · **Name status:** Confirmed · **Skill folder:** `q1-2027-phase-1/trifecta-alert-to-resolution` · **Draft:** v0.1.0 alpha

**What it does.** Takes one Datto RMM alert to resolution: diagnoses the device, hands the fix to Run Quick Job, records the outcome on the linked Autotask ticket and links the IT Glue configuration.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Autotask to Datto RMM device mapping: Requested across products. Until then: Finds the ticket by the alert's ticket number or the hostname.
- Close a ticket: Requested from the Autotask team. Until then: Posts the note; the technician closes the ticket.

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
- Given Autotask to Datto RMM device mapping is not available, when the Skill runs, then it does what its Tool status says (Finds the ticket by the alert's ticket number or the hostname) and names the gap in the Coverage line
- Given Close a ticket is not available, when the Skill runs, then it does what its Tool status says (Posts the note; the technician closes the ticket) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-TF-2 Ticket-to-Device Resolver
**Epic:** RMM-31351 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/trifecta-ticket-to-device-resolver` · **Draft:** v0.1.0 alpha

**What it does.** Finds the Datto RMM device behind an Autotask ticket from the configuration item, hostnames in the text, the contact's devices and the company.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Autotask to Datto RMM device mapping: Requested across products. Until then: Uses the configuration item, hostnames, contact and site as signals.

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
- Given Autotask to Datto RMM device mapping is not available, when the Skill runs, then it does what its Tool status says (Uses the configuration item, hostnames, contact and site as signals) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-TF-3 Alert Enrichment for Tickets
**Epic:** RMM-31351 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/trifecta-alert-enrichment-for-tickets` · **Draft:** v0.1.0 alpha

**What it does.** Enriches Autotask tickets created from Datto RMM alerts with the device's state now, its recent alerts and its IT Glue configuration, as a draft internal note.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Autotask to Datto RMM device mapping: Requested across products. Until then: Links through the alert UID in the ticket description.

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
- Given a draft, when the technician has not approved the exact text and ticket, then nothing is written to Autotask
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Autotask to Datto RMM device mapping is not available, when the Skill runs, then it does what its Tool status says (Links through the alert UID in the ticket description) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-TF-4 Repeat Alert to Problem Ticket
**Epic:** RMM-31351 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/trifecta-repeat-alert-to-problem-ticket` · **Draft:** v0.1.0 alpha

**What it does.** Finds alerts that repeat across a device or a client and drafts one Autotask problem ticket for each repeating pattern, linking the incident tickets.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Device job history: Requested from the Datto RMM team. Until then: Fixes between repeats reported as not known.
- Autotask to Datto RMM device mapping: Requested across products. Until then: Tickets matched by the alert's ticket number.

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
- Given a draft, when the technician has not approved the exact text and ticket, then nothing is written to Autotask
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given Device job history is not available, when the Skill runs, then it does what its Tool status says (Fixes between repeats reported as not known) and names the gap in the Coverage line
- Given Autotask to Datto RMM device mapping is not available, when the Skill runs, then it does what its Tool status says (Tickets matched by the alert's ticket number) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-TF-5 Undocumented Device Finder
**Epic:** RMM-31351 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/trifecta-undocumented-device-finder` · **Draft:** v0.1.0 alpha

**What it does.** Finds Datto RMM devices with no matching IT Glue configuration, or whose configuration is out of date, per client.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- IT Glue flexible assets: Requested from the IT Glue team. Until then: Server runbooks counted as not known.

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
- Given IT Glue flexible assets is not available, when the Skill runs, then it does what its Tool status says (Server runbooks counted as not known) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q1A-TF-6 Ticket Handover Summary
**Epic:** RMM-31351 · **Product:** Trifecta · **Type:** Find · **Name status:** Proposed · **Skill folder:** `q1-2027-phase-1/trifecta-ticket-handover-summary` · **Draft:** v0.1.0 alpha

**What it does.** Writes a handover summary for one ticket or a set of tickets: where it stands, what was tried, the device's state now, the relevant documentation and the next step.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `tally.py`. Not yet run against a live tenant.

**Tool dependencies.**
- Document content search: Requested from the IT Glue team. Until then: Documents found by title only.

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
- Given Document content search is not available, when the Skill runs, then it does what its Tool status says (Documents found by title only) and names the gap in the Coverage line
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure
