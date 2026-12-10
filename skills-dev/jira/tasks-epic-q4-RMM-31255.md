# Tasks for RMM-31255: one per Skill (15)

Version 3, 23 Nov 2026. Paste each card into a Task under the Epic, or import `50-Skills-Tasks.csv`.

#### Q4-AT-1 Ticket Triage and Routing
**Epic:** RMM-31255 · **Product:** Autotask · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `autotask/autotask-ticket-triage-and-routing` · **Draft:** v0.1.0 alpha

**What it does.** Reads a new Autotask ticket, the company's earlier tickets and the linked device, and proposes the queue, issue type, sub-issue type, owner and priority from how the same company's similar tickets were handled before, with the tickets it learned from shown.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `triage_rank.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Reconcile with Kaseya's Ticket Triage Digital Specialist (hand off or extend).
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-AT-2 Stale and Waiting Ticket Sweep
**Epic:** RMM-31255 · **Product:** Autotask · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `autotask/autotask-stale-and-waiting-ticket-sweep` · **Draft:** v0.1.0 alpha

**What it does.** Finds open Autotask tickets that have gone quiet, ranks them, and drafts one short nudge per ticket for a technician to post.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `stale_rank.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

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
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-AT-3 Repeat Contact and Duplicate Ticket Finder
**Epic:** RMM-31255 · **Product:** Autotask · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `autotask/autotask-repeat-contact-and-duplicate-ticket-finder` · **Draft:** v0.1.0 alpha

**What it does.** Finds contacts who have raised the same kind of issue three or more times in 30 days, contacts with several tickets open at once, and open tickets that look like duplicates of each other, and proposes which ticket to keep.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `dup_find.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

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
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-IT-1 Documentation Coverage League
**Epic:** RMM-31255 · **Product:** IT Glue · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `itglue/itglue-documentation-coverage-league` · **Draft:** v0.1.0 alpha

**What it does.** Read-only league table of documentation across the organisations in an IT Glue account.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `doc_league.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Reconcile with Kaseya Assist gap detection planned for Q4 2026.
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-IT-2 Configuration Hygiene
**Epic:** RMM-31255 · **Product:** IT Glue · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `itglue/itglue-configuration-hygiene` · **Draft:** v0.1.0 alpha

**What it does.** Read-only hygiene check of IT Glue configurations for one organisation or the account, matched against Datto RMM.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `config_hygiene.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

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
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-1 Disk Space Rescue and Forecast
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Fix · **Name status:** Confirmed · **Skill folder:** `drmm/drmm-disk-space-rescue-and-forecast` · **Draft:** v0.1.0 alpha

**What it does.** Finds the disks that are full or filling in a Datto RMM account, a site or one device, shows what is eating them and, only after the user's yes to an exact preview, frees space on one device at a time.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `disk_rank.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Align with Run Quick Job: hand each fix to `drmm-run-quick-job` as a run request instead of running the Quick Job path itself (v0.2.0), so approval and audit are built once.
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given a fix is proposed, when it is handed over, then it is a run request for one device to `drmm-run-quick-job`, and nothing runs before the technician's yes
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-2 Patch Failure Recovery
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Fix · **Name status:** Confirmed · **Skill folder:** `drmm/drmm-patch-failure-recovery` · **Draft:** v0.1.0 alpha

**What it does.** Finds out why patches fail on a Datto RMM device and fixes the cause one step at a time, only after the user's explicit yes to an exact preview.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `patch_cause.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Align with Run Quick Job: hand each fix to `drmm-run-quick-job` as a run request (v0.2.0).
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given a fix is proposed, when it is handed over, then it is a run request for one device to `drmm-run-quick-job`, and nothing runs before the technician's yes
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-3 Reboot Debt Finder
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Fix · **Name status:** Confirmed · **Skill folder:** `drmm/drmm-reboot-debt-finder` · **Draft:** v0.1.0 alpha

**What it does.** Finds the devices in a Datto RMM account, a site or one device that still need a restart to finish patching, ranks them (servers first, devices behind on patching and long-running devices before the rest), flags which can restart now and which need a maintenance window, and restarts them one device at a time, only after the user's explicit yes to an exact preview.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `reboot_rank.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Align with Run Quick Job: hand each reboot to `drmm-run-quick-job` as a run request (v0.2.0).
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given a fix is proposed, when it is handed over, then it is a run request for one device to `drmm-run-quick-job`, and nothing runs before the technician's yes
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-4 Run Quick Job
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Fix · **Name status:** Confirmed · **Skill folder:** `drmm/drmm-run-quick-job` · **Draft:** v0.1.0 alpha

**What it does.** Runs one approved Component on one Datto RMM device as a Quick Job, after the user's explicit yes to an exact preview, and checks the result against the finding that made the run necessary.

**State.** Drafted as a very early alpha (v0.1.0). No bundled script. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Settle approval and audit with the MCP team: who is recorded as the actor, where the run is recorded, what a failed run leaves behind.
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given a run request, when it is processed, then the six steps run in order, the preview names device, Component and variables, and nothing runs before the technician's yes
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-5 Device Troubleshooter
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Fix · **Name status:** Confirmed · **Skill folder:** `drmm/drmm-device-troubleshooter` · **Draft:** v0.3.0 alpha

**What it does.** Guided troubleshooting of one Datto RMM computer from a plain question, for example drmm-device-troubleshooter "NWL-WS07" "Why is this computer so slow".

**State.** Drafted as a very early alpha (v0.3.0). No bundled script. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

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
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-6 Account Change and Activity Audit
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `drmm/drmm-account-change-and-activity-audit` · **Draft:** v0.1.0 alpha

**What it does.** Read-only audit of the Datto RMM activity log for the account, a device filter of up to 100 devices, or one device, over a stated time window.

**State.** Drafted as a very early alpha (v0.1.0), 9 Dec 2026. Backfills slot Q4-DR-6 (Print Spooler Reset, folded into the Device Troubleshooter). Bundled script `activity_audit.py` with unit tests. Script run on one account-wide page from the test tenant on 9 Dec 2026.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Confirm the review terms (API keys, user, role, delete, remote, security) with the owner, and find the activity action names for remote sessions.
3. Run on the test tenant over several pages; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given activity rows with source IP addresses, when the answer is shown, then no IP address appears, only a count per user
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-7 Morning Operations Pulse
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `drmm/drmm-morning-pulse` · **Draft:** v0.3.0 alpha

**What it does.** Daily read-only operations briefing for a Datto RMM account.

**State.** Drafted as a very early alpha (v0.3.0). No bundled script. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Reconcile the name and scope with RMM-30275 to RMM-30277.
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-8 Alert Noise Review
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `drmm/drmm-alert-noise-review` · **Draft:** v0.2.0 alpha

**What it does.** Read-only alert fatigue review for a Datto RMM account or chosen sites.

**State.** Drafted as a very early alpha (v0.2.0). No bundled script. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Reconcile the name and scope with RMM-30275 to RMM-30277.
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-DR-9 Stale and Ghost Device Finder
**Epic:** RMM-31255 · **Product:** Datto RMM · **Type:** Find · **Name status:** Proposed · **Skill folder:** `drmm/drmm-stale-and-ghost-devices` · **Draft:** v0.2.0 alpha

**What it does.** Read-only inventory audit of a Datto RMM account.

**State.** Drafted as a very early alpha (v0.2.0). No bundled script. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name (proposed) and Find or Fix.
2. Reconcile the name and scope with RMM-30275 to RMM-30277.
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure

#### Q4-TF-1 Close-out Sweep
**Epic:** RMM-31255 · **Product:** Trifecta · **Type:** Find · **Name status:** Confirmed · **Skill folder:** `trifecta/trifecta-close-out-sweep` · **Draft:** v0.1.0 alpha

**What it does.** Finds the open Datto RMM alerts whose condition is already over - the device is back online, the patch is installed, the metric has recovered - links each to the Autotask ticket raised from it, groups them by cause, and, only after the user approves the exact list, resolves the alerts and adds a proof note to each open ticket.

**State.** Drafted as a very early alpha (v0.1.0). Bundled script: `close_out.py`. Not yet run against a live tenant.

**Tool dependencies.** None: runs on today's tools.

**Work to finish.**
1. Review the draft with the Skill owner; confirm the name and Find or Fix.
2. Move to the scope pattern (SR-1.10): scope statement, Start with, Ask next, hand-over.
3. Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.
4. Run the readme, a normal question, an empty scope and a tool timeout; record the results.
5. Publish as alpha once the acceptance criteria pass.

**Acceptance criteria**
- Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call
- Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read
- Given a value the tools do not return, when the answer is built, then it says not known and never shows zero
- Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool
- Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next
- Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure
