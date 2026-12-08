# Datto RMM Skill gap check

**Date:** 29 November 2026 (America/New_York)

**Scope:** Read-only review of public Datto RMM documentation, the official Kaseya MCP server and Skills docs, and the skills-dev plan on disk. This is not a tenant test. No live Datto RMM API or MCP calls were made, and `.env` was not read.

Open decisions from this review go to Sean.

## Sources

The connector inventory comes from the official Kaseya MCP servers README tool catalog, cross-checked against official prebuilt Skill `connector-notes.md` files in the public `Datto-RMM-plugin-0.1.0.zip` (drmm v0.4.0 notes, measured 30 September 2026). API coverage comes from the official Datto RMM API v2 help page and the Datto RMM 15.1.0 release notes. A community copy of the official OpenAPI document (josh-fisher/datto-rmm, version 2.0.0 Build 1.22.1-576; that site's operations page is dated 11 January 2026) was used only to name paths and schemas already implied by official help, or to flag fields that help summarizes as `/v2/audit/*`. That snapshot predates the 15.1.0 patch endpoints, which were taken from official help instead.

The planned, backlog, installed, and folded Skills were read from `README.md`, `jira/CHANGES-v3.md`, the Initiative and Epic drafts, and the Skill folders under `q4-2026/`, `q1-2027-phase-1/`, `q1-2027-phase-2/`, `backlog/`, and `_backup-installed-2026-11-18/`. Official Kaseya Skills were taken from the 17 November 2026 product page and `RMM/DRMM-Skills-documentation.md` in the kaseya/mcp-servers repo.

Claims below are marked **confirmed** when they come from those official docs, the official MCP tool table, official connector-notes, or the on-disk plan. Claims marked **inferred** or **unconfirmed** are called out in place. Endpoints and MCP tools that could not be confirmed are not invented.

## The 16 confirmed MCP tools

The official Kaseya MCP servers README publishes this Datto RMM tool set. Write tools preview by default and require explicit confirmation.

**Read**

- `list_sites` — paginated sites in the authenticated tenant
- `get_site` — details for one site
- `list_devices` — list and search devices, with optional site, device filter, hostname, device ID, or MAC address filtering
- `get_device` — details for one managed device
- `get_device_audit` — hardware, storage, network, and operating-system audit for a device
- `list_device_software` — paginated audited software on a device
- `list_patches` — patch information for a device or site, including installation and approval status
- `list_activity_logs` — activity history scoped by device, device filter, or account, with time-range filtering and cursor pagination
- `list_device_filters` — default, custom, or site-specific device filters
- `list_components` — paginated catalog of automation components available for execution
- `get_job_status` — job status, per-device results, and available stdout and stderr
- `list_alerts` — paginated open or resolved alerts for a device, site, or account
- `get_alert` — details of one monitoring alert

**Write**

- `update_device_udfs` — update selected device user-defined fields without modifying omitted fields
- `create_job` — run an automation component on a device and return the job UID
- `resolve_alert` — resolve a monitoring alert; already-resolved alerts are left unchanged

The workspace path `_shared/quick-job-path.md` uses `list_components`, `get_device`, `get_device_audit`, `create_job`, and `get_job_status`, which matches this catalog. Kaseya's README and pre-release terms describe the same write surface in prose: run components, update device fields, and resolve alerts.

This is not claimed to be a dump of a live MCP session. It is the published catalog. No other Datto RMM MCP tool names were confirmed in official docs.

## API endpoints beyond the connector

Official API v2 help documents a wider REST surface than the 16 MCP tools. Unless noted, these paths are **confirmed** on the official help permissions tables.

**Devices.** `GET /v2/device/{deviceUid}`; `GET /v2/device/id/{deviceUid}`; `GET /v2/device/macAddress/{macAddress}`; `GET /v2/device/{deviceUid}/alerts/open`; `GET /v2/device/{deviceUid}/alerts/resolved`; `PUT /v2/device/{deviceUid}/quickjob`; `PUT /v2/device/{deviceUid}/site/{siteUid}` (move a device); `POST /v2/device/{deviceUid}/Warranty`; `POST /v2/device/{deviceUid}/udf`. Added in 15.1.0 and listed on official help: `GET /v2/device/{deviceUid}/patches`; `GET /v2/device/{deviceUid}/policies/patch-management`.

**Sites.** `GET /v2/site/{siteUid}`; `GET /v2/site/{siteUid}/devices`; `GET /v2/site/{siteUid}/devices/network-interface`; `GET /v2/site/{siteUid}/alerts/open`; `GET /v2/site/{siteUid}/alerts/resolved`; `GET /v2/site/{siteUid}/filters`; `GET /v2/site/{siteUid}/variables`; `GET /v2/site/{siteUid}/settings`; `PUT /v2/site`; `POST /v2/site/{siteUid}`; site variable create/update/delete; proxy settings create/update/delete. Official help also lists `GET /v2/site/{siteUid}/patches`. The 15.1.0 release notes write that last path as `GET /v2/sites/{siteUid}/patches` (plural `sites`). That difference is unresolved here; the permissions table uses the singular `/v2/site/` form consistent with the rest of the API.

**Account.** `GET /v2/account`; `GET /v2/account/sites`; `GET /v2/account/devices`; `GET /v2/account/users`; `GET /v2/account/components`; `GET /v2/account/variables`; `GET /v2/account/alerts/open`; `GET /v2/account/alerts/resolved`; account variable create/update/delete.

**Audit, jobs, filters, alerts, activity, system.** Official help confirms `GET /v2/audit/*` as a family, `GET /v2/job/{uid}`, `GET /v2/job/{uid}/components`, `GET /v2/filter/default-filters`, `GET /v2/filter/custom-filters`, `GET /v2/alert/{alertUid}`, `POST /v2/alert/{alertUid}/resolve`, `GET /v2/activity-logs/`, and the `/v2/system` status, pagination, and request-rate routes.

The community OpenAPI snapshot, used only as a secondary source and **not** as a live official spec, names these audit and job paths that official help groups under `/v2/audit/*` and `/v2/job/*`: `GET /v2/audit/device/{deviceUid}`; `GET /v2/audit/device/{deviceUid}/software`; `GET /v2/audit/printer/{deviceUid}`; `GET /v2/audit/esxihost/{deviceUid}`; `GET /v2/audit/device/macAddress/{macAddress}`; `GET /v2/job/{jobUid}/results/{deviceUid}`; stdout and stderr variants. It also lists `GET /v2/account/dnet-site-mappings`, `POST /v2/user/resetApiKeys`, and deprecated mute/unmute alert routes (the snapshot itself says mute/unmute ended in 8.9.0). Those extra paths were **not** re-confirmed on the official help permissions tables, except where help already covers the tag.

The same official help and OpenAPI snapshot do **not** document endpoints for scheduled jobs, reports, monitor or policy CRUD (other than the 15.1.0 device patch-policy GET), Software Management catalogs or policies, ComStore browsing, network discovery inventories, Active Directory lists, encryption or BitLocker or FileVault state, local administrators, Office update channel, or starting Web Remote. Do not invent those endpoints.

The community Device schema includes fields the official MCP catalog does not expose as their own tools: `warrantyDate`, `udf1`–`udf30`, `domain`, `lastLoggedInUser`, `creationDate`, `lastAuditDate`, `lastReboot`, `cagVersion`, `displayVersion`, `softwareStatus`, `webRemoteUrl`, `networkProbe`, `onboardedViaNetworkMonitor`, and `deviceClass`. Official product help says the UI supports up to 300 user-defined fields; the OpenAPI schema only shows 30. `softwareStatus` has no documented meaning in that schema; treating it as Software Management compliance would be **inferred** and is not safe to plan on.

## Connector-notes field drops

Official Skill connector-notes (drmm v0.4.0, measured live on 30 September 2026, **confirmed** as published notes, not re-measured here) say a tool result larger than about 50 KB fails in Claude Desktop, and they cap pages at devices 100, open alerts 100, resolved alerts 50, sites 100, device software 250, patches 100, and components 50.

They also say `list_devices` and `get_device` return a trimmed shape: hostname, device UID, site UID, device type, operating system, online, lastSeen, rebootRequired, patch counters, and antivirus product/status. **Not available through this connector**, per those notes: creation or enrolment date, last audit date, numeric device ID, UDFs, domain, last logged-in user, and warranty. `lastSeen` is not a heartbeat on online devices.

That matters for planning. Several API fields exist on the official or OpenAPI device object, but today's connector may not return them. A Skill that needs warranty, UDFs, domain, or creation date is not ready on today's tools until the connector passes those fields through, even if the API already has them.

## Planned, backlog, installed, and folded Datto RMM Skills

**Q4 2026:** Disk Space Rescue and Forecast; Patch Failure Recovery; Reboot Debt Finder; Run Quick Job; Device Troubleshooter; Morning Operations Pulse; Alert Noise Review; Stale and Ghost Device Finder.

**Q1 2027 Phase 1:** Encryption Coverage; Local Admin Audit; Office Update Channel Check; Alert Storm Triage; Device Job History Review; Smart Filter Builder; Runaway Process Recovery; Security Agent Recovery.

**Q1 2027 Phase 2:** Network Discovery and Unmanaged Device Finder.

**Backlog (not in the Jira Epics):** Rogue and Competing Tool Cleanup; EDR and Defender Health; Agent Coverage and Health; Job and Automation Run Review; Shadow AI Inventory; Windows 10 Exit Planner.

**Folded into Device Troubleshooter** (CHANGES-v3 and the Q4 Epic): Print Spooler Reset; Stopped Service Recovery; Agent Check-in Repair.

**Installed official Kaseya Skills (nine),** shipped as early-access prebuilt Skills: Morning Pulse; Device Quick Look; Stale and Ghost Devices; Patch Posture; Security Coverage Gaps; Device Timeline; OS Lifecycle; Software Finder; Alert Noise Review. The skills-dev backup from 18 November 2026 only kept four folders: Morning Pulse, Alert Noise Review, Stale and Ghost Devices, and Sean's Device Troubleshooter. The other official Skills are documented in the public repo and product page, not in that backup.

**IT Glue Skills** named in the README (organization overview, environment review, and the rest) are out of scope for this Datto RMM gap list, except where CHANGES-v3 already flags overlap decisions for Sean.

The Initiative stays at 50 Skills, with 49 named and one slot still open.

## Planned Skills whose required data does not exist in the API

These blockers are **confirmed** against official API help and the OpenAPI snapshot: the needed data is not in the documented REST API. A ComStore component is not a substitute for a read API, though some of those components exist in 15.1.0 release notes and could be run later through Run Quick Job if Sean wants a workaround.

- **Encryption Coverage (Q1A-DR-1).** No encryption, BitLocker, FileVault, or TPM field on device or audit schemas. The 15.1.0 notes mention ComStore components named BitLocker & TPM Audit and FileVault 2.
- **Local Admin Audit (Q1A-DR-2).** No local-administrator field in the API. The 15.1.0 notes mention Administrative User Monitor.
- **Office Update Channel Check (Q1A-DR-3).** Software audit objects are only name and version. There is no Office channel field. The 15.1.0 notes mention Audit Microsoft 365 Apps (Office) Click2Run Channel.
- **Smart Filter Builder (Q1A-DR-6).** Filters are GET-only. There is no create or update filter endpoint.
- **Network Discovery and Unmanaged Device Finder (Q1B-DR-1).** There is no network-discovery inventory API and no Active Directory API in Datto RMM v2. The OpenAPI device schema has `networkProbe` and `onboardedViaNetworkMonitor`, which would not list unmanaged discoveries even if the connector exposed them.
- **Device Job History Review (Q1A-DR-5) and backlog Job and Automation Run Review.** There is no list-jobs or scheduled-jobs endpoint. You can only `GET /v2/job/{uid}` after you already have the UID, and `create_job` returns a UID for a job you just started. `list_activity_logs` may mention jobs — official Device Timeline uses the activity log this way — but that is not job history or stdout. Scheduled jobs exist in the product UI and have no API in this review.

## Alert Storm cap note

**Alert Storm Triage (Q1A-DR-4)** is not an API-data gap. Official help documents paged open and resolved alert lists at account, site, and device scope, and the MCP catalog includes `list_alerts`. The draft asks to "lift the 50-alert cap." Official connector-notes cap resolved-alert pages at 50 rows because of the Claude Desktop result-size limit. The data exists; the blocker is connector or host page size, not a missing endpoint.

## Official Kaseya Skills not in the plan, and overlaps

Six official Skills are not named in the 50 or the backlog: Device Quick Look, Patch Posture, Security Coverage Gaps, Device Timeline, Software Finder, and OS Lifecycle. Morning Pulse, Alert Noise Review, and Stale and Ghost Devices are already in Q4 as evolved copies of the installed Skills.

Overlaps to keep in mind, rather than rebuild:

- Device Quick Look is read-only triage of one device. Device Troubleshooter diagnoses and hands a fix to Run Quick Job. They complement each other.
- Patch Posture reports patch exposure and failing updates. Patch Failure Recovery is the fix path.
- Security Coverage Gaps is a vendor-neutral AV/EDR coverage audit. Security Agent Recovery and backlog EDR and Defender Health sit next to it, one as a fix and one as a deeper health check.
- Software Finder already searches installed software, versions, and shadow-IT style categories. Backlog Shadow AI Inventory and Rogue and Competing Tool Cleanup overlap that ground.
- OS Lifecycle already covers Windows, Server, macOS, common Linux, and ESXi end of life. Backlog Windows 10 Exit Planner is a narrower upgrade-planning slice.
- Device Timeline is a per-device activity and alert timeline. Nothing in the plan is a standalone equivalent; Morning Pulse only reads overnight activity.

Those six should not take the open fiftieth slot unless Sean is formally adopting or extending the official Skills. MSPs who install the early-access pack already have them.

## Ranked gap candidates

These are Datto RMM capability areas an MSP technician would want a Skill for, that no planned, backlog, or official installed Skill already covers as its main job. They are ranked by value and by readiness on today's 16 MCP tools. Official Skills and existing plan items are treated as coverage, not as new candidates.

| Rank | Proposed name | One-line job | Type | Today's tools vs missing | Overlap | Value / readiness |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account Change and Activity Audit | Account-wide view of who ran jobs, started remote sessions, changed devices, or resolved alerts | Find / Report | Ready: `list_activity_logs` is documented to scope by device, filter, or account; `list_sites` and `list_devices` for context | Device Timeline is one device; Morning Pulse only looks overnight | High / ready now |
| 2 | Backup Coverage and Failure Review | Find devices missing backup agents, and surface backup-failure alerts | Find / Report | Ready: `list_alerts`, `list_devices`, `list_device_software`, `list_device_filters`. The OpenAPI alert schema includes `BackupManagementContext` (**secondary source**). Whether the MCP tool returns that typed context is **unconfirmed** | Morning Pulse and Device Quick Look already touch backup-like signals | High / ready now, some overlap |
| 3 | Hardware Refresh and Warranty Planner | Old or out-of-warranty hardware, by site, for QBRs | Find / Report | API has `warrantyDate` and `creationDate`; `get_device_audit` can supply model and memory. Official connector-notes say warranty and creation date are stripped from `get_device` and `list_devices` | None in the plan. OS Lifecycle covers operating systems, not hardware age or warranty | High / partial until the connector passes warranty through |
| 4 | Agentless and Network Estate Review | SNMP gear, printers, ESXi hosts, network probes, and discovery-onboarded devices that are already in RMM | Find | Partial: `list_devices` can use type or class. Community OpenAPI also has printer and ESXi audit paths and `GET /v2/site/{siteUid}/devices/network-interface`, which are not in the official MCP tool list | Q1B-DR-1 is about unmanaged discovery, which has no API | Medium-high / partial |
| 5 | Component Library Hygiene | Duplicate, credential-required, or poorly described components in the account library | Find | Ready for a catalog review: `list_components` / `GET /v2/account/components`. Cannot prove a component is unused without a job-list API | Run Quick Job uses the library but does not review it | Medium / catalog ready, usage blocked |
| 6 | Filter Inventory Review | Custom, default, and site filters, including ones that look stale or overlapping | Find | Ready to list: `list_device_filters`. API filter objects have created and updated dates; the MCP field set is **unconfirmed**. No usage metrics exist in the API | Smart Filter Builder is a create Skill and is API-blocked | Medium / ready to list |
| 7 | Unticketed Critical Alert Review | Critical or high alerts that never opened a PSA ticket | Find | Ready: `list_alerts` and `get_alert`. Official help and the OpenAPI alert schema include `ticketNumber`, `createsTicket`, and response actions | Close to Alert Noise Review, which flags tickets nobody needed. This is the inverse question | Medium-high / ready, better as an extension than a new Skill |
| 8 | UDF Completeness Review | Missing or inconsistent device UDFs, with an optional approved fill | Find, optional Fix | API: `udf1`–`udf30` on GET device, and `POST /v2/device/{deviceUid}/udf`. MCP has `update_device_udfs`, but connector-notes say UDFs are not returned on read. Product help allows 300 UDFs; the API schema only shows 30 | None | High / blocked on UDF reads in the connector |
| 9 | Site and Account Variable Hygiene | Missing or drifted site and account variables that components expect | Find, optional Fix | API has full variable CRUD. There are no MCP tools for variables | None | Medium-high / needs new MCP tools; API exists |
| 10 | Patch Policy Assignment Review | Devices with no Patch Management policy assigned | Find | Official 15.1.0 API: `GET /v2/device/{deviceUid}/policies/patch-management`. Not in the MCP tool list; `list_patches` is patches, not policies | Patch Posture and Patch Failure Recovery look at patch results, not policy assignment | High / API yes, MCP tool not published |
| 11 | RMM User and API Access Review | Disabled users, stale last access, and a user inventory | Find | API: `GET /v2/account/users`. No `list_users` MCP tool. Whether API-key presence is in the payload is **unconfirmed** | None | Medium-high / needs a new MCP tool |
| 12 | Mis-sited Device Review | Devices whose domain, IP, or hostname look like the wrong site | Find; a move would be Fix | Find may work with `list_devices` only if domain or IP survive the trimmed shape (connector-notes say domain is omitted). API can `PUT /v2/device/{deviceUid}/site/{siteUid}`; no move tool is in the MCP catalog | Stale and Ghost Devices is about dead or duplicate records, not living devices on the wrong site | Medium / find uncertain, fix not in MCP |
| 13 | Software Management Posture | Third-party update compliance, separate from Windows Patch Posture | Find | The OpenAPI device field `softwareStatus` has no documented meaning. 15.1.0 added Software Management UI columns, not documented SM API endpoints. No Software Management catalog or policy API was confirmed | Official Patch Posture is OS patches | High / not ready; do not assume an SM API |

If Sean wants a ready-today fill for the open fiftieth slot, Account Change and Activity Audit is the cleanest net-new Skill. Backup Coverage and Failure Review is next, with overlap to watch. Hardware Refresh is the strongest QBR-facing idea once warranty is visible in the connector.

Product areas that stay blocked, and should not be promised as Skills until an API exists: scheduled-job review, report management, monitor or policy builders, ComStore browsing, launching Web Remote, and unmanaged network discovery (already planned, already blocked). Remote-session *audit* can ride inside Account Change and Activity Audit, because official Device Timeline already reads remote sessions from the activity log.

## Confirmed versus inferred

**Confirmed:** the 16 MCP tools and their published descriptions; official API v2 paths in the help permissions tables; the 15.1.0 device and site patch routes and the device patch-policy route; the absence of scheduled-job, report, discovery, filter-create, encryption, local-admin, and Office-channel endpoints from official help and the OpenAPI snapshot; connector page-size caps and trimmed device fields, as published in official connector-notes; the planned, backlog, folded, and official Skill names; alert paging in the API, so Alert Storm is a cap issue rather than missing data.

**Inferred or unconfirmed, and labelled as such above:** job mentions in activity logs as a partial stand-in for job history; BackupManagementContext reaching the MCP `list_alerts` payload; `softwareStatus` meaning Software Management compliance; whether `get_site` returns site settings; whether printer and ESXi audit paths will ever be wrapped as MCP tools; whether user objects include API-key metadata; the official help versus release-notes spelling of the site patch path (`/v2/site/` vs `/v2/sites/`); ComStore components as a workaround for the three Phase 1 Find Skills that have no read API.

The community OpenAPI snapshot is a January 2026 copy of official Swagger and is missing later 15.1.0 patch routes. Official Swagger itself was not fetched, because it lives on platform API hosts and this review made no live API calls.

## Source URLs

- Datto RMM API v2 help: https://rmm.datto.com/help/en/Content/2SETUP/APIv2.htm
- Official Swagger and OpenAPI locations named by that help page (not fetched in this review): `https://[platform]-api.centrastage.net/api/swagger-ui/index.html` and `https://[platform]-api.centrastage.net/api/v3/api-docs/Datto-RMM`
- Datto RMM 15.1.0 release notes: https://rmm.datto.com/help/en/Content/0HOME/ReleaseNotes/2026/ReleaseNotesDattoRMMv15.1.0.htm
- Policies: https://rmm.datto.com/help/en/Content/3NEWUI/Policies/Policies.htm
- Monitors: https://rmm.datto.com/help/en/Content/3NEWUI/Monitors/Monitors.htm
- Endpoint Security overview: https://rmm.datto.com/help/en/Content/3NEWUI/EndpointSecurity.htm
- Network Discovery: https://rmm.datto.com/help/en/Content/3NEWUI/Sites/NetworkDiscovery.htm
- Scheduled jobs: https://rmm.datto.com/help/en/Content/3NEWUI/Automation/Jobs/ScheduledJobs.htm
- Reports: https://rmm.datto.com/help/en/Content/3NEWUI/Analytics/Reports/Reports.htm
- User-defined fields: https://rmm.datto.com/help/en/Content/3NEWUI/Devices/UserDefinedFields.htm
- Datto RMM MCP server and Skills product page (17 November 2026): https://www.kaseya.com/platform/innovations/datto-rmm-mcp-server-and-skills/
- Official MCP servers repo, tool catalog, and setup: https://github.com/kaseya/mcp-servers and https://github.com/kaseya/mcp-servers/blob/main/README.md
- Official Datto RMM Skills documentation: https://github.com/kaseya/mcp-servers/blob/main/RMM/DRMM-Skills-documentation.md
- Community OpenAPI snapshot used as a secondary source: https://github.com/josh-fisher/datto-rmm/blob/main/specs/datto-rmm-openapi.json
- Community operations note on that snapshot (dated 11 January 2026): https://josh-fisher.github.io/datto-rmm/operations/
