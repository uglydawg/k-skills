# Kaseya MCP bugs to report: Datto RMM and Autotask, 9 Dec 2026

Draft for review. Found while testing Skills on the Datto RMM test tenant (30 Nov to 9 Dec) and the Autotask demo tenant (4 Dec).

**Fix status.** The `kaseya/mcp-servers` repo holds only `.mcpb` bundles and docs. The DRMM bundle is a bridge to Datto's hosted server, so there is no source to check. Latest commit is 7 Dec 2026 (README edits). There is no changelog and no release list. The repo has 1 GitHub issue ever (#30, Autotask note visibility, closed). Nothing in the repo mentions any item below. Items marked "seen 8–9 Dec" were still present on the live hosted server, which runs current code, so they are **not fixed**.

No raw Datto or Autotask REST call has been made to compare against. Where an item says the REST API has a field, that is from memory of the API and needs checking.

## Datto RMM MCP: likely bugs

| # | Bug | Evidence | Expected | Last seen | Fixed? |
|---|---|---|---|---|---|
| 1 | `device_type` returns chassis or model text, not the device category | Values across all reads: "Main System Chassis" 224, "Desktop" 146, "Server" 40, "Notebook" 36, "MacBook Pro" 12, "Laptop" 6, "Mac Mini" 4. In filter "All Server O/S", 164 of 166 rows say "Main System Chassis". | Category: Server, Desktop, Laptop. I think REST has `deviceType.category` separate from `deviceType.type`; verify. | 9 Dec | No |
| 2 | `get_device` returns only 10 fields | Keys: antivirus, device_type, device_uid, hostname, lastSeen, online, operatingSystem, patch, rebootRequired, siteUid. | Last reboot, last audit date, IP addresses, last logged-in user, UDFs, site name. I believe REST has `lastReboot`, `lastAuditDate`, `intIpAddress`, `lastLoggedInUser`, `udf`; verify. | 9 Dec | No |
| 3 | Alert diagnostics missing for whole monitor types | Alerts with `diagnostics`: patch 0 of 4, event log 0 of 42, online/offline 0 of 51, component script 4 of 55, disk usage 6 of 8. Same through `get_alert`. | Patch alerts carry KB and result code. Event-log alerts carry event source and ID. Likely in the REST `alertContext` object; MCP may pass only `diagnostics`. Verify against REST. | 9 Dec | No |
| 4 | Activity-log `summary` cut at about 200 characters | CAIT-AZ-SQL, 8–9 Dec: every `summary` is a JSON string cut mid-key with "…", for example ending `"job.id":129300…`. Component name and job result are not visible. DEVICE rows have no actor; USER rows do (`actor`, 9 Dec recheck). | Parsed fields, or the full summary, plus who ran it. | 9 Dec | No |
| 5 | Dates come in three formats | `list_activity_logs` `date`: 1796763898.96 (seconds, float). `lastSeen`, alert `timestamp`, job `dateCreated`: 1796743311000 (ms). `list_patches` `releaseDate`: "2021-03-09 00:00:00" (string, no timezone). | One format across tools. | 9 Dec | No |
| 15 | `lastSeen` stale while the agent is active | CAIT-AZ-SQL: `lastSeen` 3 Dec 09:28 UTC. Same device raised and auto-resolved component-script alerts 9 Dec 05:41 and 10:32 UTC, and ran Quick Job `77de78b9` 8 Dec 21:04:59 UTC (stderr returned). | `lastSeen` tracks the last check-in. | 9 Dec | No |
| 16 | `get_device_audit` `sections_available` is a fixed list | Same 5 sections for Windows, macOS, Linux and ESXi. No device returns an `operating_system` section. ESXi returns no storage or datastores. | List only sections present in `data`, and return the OS section. | 9 Dec | No |
| 17 | Audit NICs have no IP addresses | Windows, macOS, Linux, ESXi: `nics` carry MAC, type, instance only. | IPv4/IPv6 per NIC. Verify REST has them. | 9 Dec | No |
| 18 | No input check on `max` | `max:0` and `max:-5` return upstream HTTP 500 "Retry later or contact support". `max:1.5` returns bare "Bad Request". `max:500` returns a clear 400. | Clear 400 for 0, negative and non-integer. | 9 Dec | No |
| 19 | MAC lookup rejects the format the audit returns | `get_device_audit` returns `AA:BB:CC:DD:EE:FF`. `list_devices mac_address` with that value: 400 "format: XXXXXXXXXXXX". `AABBCCDDEEFF` and `aabbccddeeff` work. | Strip separators before calling upstream. | 9 Dec | No |
| 20 | Activity rows say `has_output:true`, no tool returns it | Account-wide log, CAIT-AZ-SQL `offline_task` 8 Dec 03:47 UTC: `has_output:true`. No tool takes an activity id. | A way to read the output, or drop the flag. | 9 Dec | No |
| 21 | `create_job` preview names no component | Preview `data` and `_enhanced` carry `component_uid` only; `_enhanced.reason` says "Show the component … to the user". Job name is `MCP job: <component_uid>`, so the DRMM job list shows a UUID, not "DattoSize". Preview shows `component_variables: []`, not the defaults that will apply. | Component name in preview and in job name; list effective variables. | 9 Dec | No |
| 22 | Activity log has no job uid | Job rows (`category: job`, `action: deployment`) carry `job.deployment_id` and a numeric `job.id` cut off in the summary (`"job.id":129300…`). `get_job_status` with a numeric id (`1077754769`, U10PC01) returns 404 `entity_not_found`. Only link: device plus time (row `date` and `job.dateCreated` 0.04 s apart for job 77de78b9). | Job uid on activity rows, or `get_job_status` by numeric id. | 9 Dec | No |
| 23 | Activity rows come back oldest first | 10 Sep–9 Dec window, max 50: rows from 10–14 Sep only. One account-wide page of 50 covered 12.4 h. A read that stops at a page cap drops the newest rows. | Newest first, or a sort param. | 9 Dec | No |
| 24 | `list_devices` gives no `total` | Site and filter reads return `count` and `nextCursor` only; `list_sites` returns `total`. `list_components` (150+ rows) and `list_device_software` give no total either. | `total` on every list. | 9 Dec | No |
| 25 | Filter 71 "Antivirus Disabled" empty while devices report `NotRunning` | Filter 71: 0 devices. BUR-DMZ-FILE1, -SQL1, -SRV1 (offline) show Datto AV `NotRunning`. May be online-only by design. | Check filter criteria. | 9 Dec | No |
| 26 | `antivirus.product` null with a status | LABAPP1, U16APP02. | Product name or omit status. | 9 Dec | No |
| 27 | Software rows carry hostnames and IPs | "Kaseya Agent (<host>.root.autopilot - <IP>)" on 2 devices. Rows are `{name, version}` only; `_enhanced` empty. | Not a bug; Skills must redact. | 9 Dec | n/a |
| 28 | Store-app versions look wrong | Every Windows 11 list ends with `Photos` and `Microsoft OneDrive` both 26.213.1101.0009 on all 5 devices, and `Copilot` with Edge's version 158.0.4370.61. | Check against the device. | 9 Dec | No |
| 29 | Audit of VMware VMs returns ~60 null `physicalMemory` rows | About 10 KB per call of nulls. | Drop empty slots. | 9 Dec | No |
| 30 | Agent version only in software list | No version field on `list_devices`, `get_device` or audit; `list_device_software` has a "Datto RMM" row (15.2.0.12507, older 4.4.x). TESTLAB (online Windows 11) has no such row in 33. | `agentVersion` on the device record. | 9 Dec | No |
| 6 | Wrong credentials surface as an OAuth error | Direct hosted connection with a wrong secret fails with an OAuth error, not "invalid credentials". | Plain 401 with an auth message. | 3 Dec | Not retested |

Write-tool previews (9 Dec, user-approved, no `confirm`): `create_job` and `update_device_udfs` both returned previews and ran nothing. UDF preview shows the current value (`from`).

## Datto RMM MCP: check before reporting

| # | Issue | Evidence | Open question |
|---|---|---|---|
| 7 | `online:true` on devices that have not checked in | 31 of 37 online devices have `lastSeen` more than 6 h old. 9 Dec recheck: CAIT-AZ-SQL is alive (see item 15), so for that device `online` is right and `lastSeen` is wrong. ESXi hosts E4434B4C0770/0798: `online:true`, `lastSeen` 1 May 2024. | For agent devices, likely item 15. For ESXi, unknown. REST check pending. |
| 8 | Alert `source.site_name` is an old site name | MIA21 alert says "RS Industries"; that site UID is now "RSIT". | API or MCP? |
| 9 | `_enhanced.hostnames` keyed by numeric device id in activity logs | `{"502248":"CAIT-AZ-SQL"}`; `list_devices device_id:502248` returns CAIT-AZ-SQL. Other tools key by `device_uid`. | Confirmed numeric id. Inconsistent, minor. Move to bugs. |

## Datto RMM MCP: requests, not bugs

| # | Request | Detail |
|---|---|---|
| 10 | Allow an account-wide `list_devices` | A call with no scope returns 400. 9 Dec: the error now names the keys ("Exactly one of site_uid, filter_id, hostname, device_id, or mac_address is required."). `hostname` alone searches account-wide, a partial workaround. |
| 11 | Expose the account timezone | Reports have to use UTC. |

## Autotask MCP

| # | Issue | Evidence | Status |
|---|---|---|---|
| 12 | Sub-issue values on tickets missing from picklist, and filters reject them | 4 Dec: tickets reference sub-issue ids 223, 225, 226, 229. 9 Dec: `describe_entity` lists exactly 40 values (105–176). `count_entities` with `subIssueType in [223,225,226,229]` fails `INVALID_FILTER_VALUE … must be one of the field's active picklist values`. Either the ids are inactive or the list is capped at 40; not known which. Inactive values still sit on tickets, so the MCP cannot filter or label them. 16 Dec: 12,434 of the 16,098 tickets with a sub-issue hold an unlisted id, and rows return `label: null`. RMM Alert tickets created 1 to 11 Dec 2026 carry ids 222, 223, 225, 226 and 229. | 16 Dec, confirmed |
| 13 | Picklist output cut at 95 fields | 9 Dec: `fieldCount` 95 is the entity's total field count, `truncated:false`. Not a cut. | Closed, not a bug |
| 14 | Connector fails to start in Claude Code | 9 Dec: "Dynamic Client Registration rejected (HTTP 404)". Cause is local: `.mcp.json` reads `${AUTOTASK_USERNAME}`/`${AUTOTASK_SECRET}`, both unset. A request with no creds gets 401 with no `WWW-Authenticate`; Claude Code then tries OAuth registration, which 404s. | Local. Drop from report, or file only "401 should not lead clients to OAuth". |
| 31 | `TicketHistory` schema lists filters that Autotask refuses | 14 Dec: `describe_entity` gives `ticketID` the operators `eq, ne, in, notIn, exist, notExist`. `query_entity` with `ticketID in [two ids]` fails: `UPSTREAM_ERROR: Autotask returned 500 … you are required to supply one and only one ticketID equals filter.` Only `eq` with one id works. | 16 Dec, confirmed |

## Autotask MCP: requests, not bugs

Found on 14 Dec 2026 while running the nine Autotask Skills on the demo tenant. Re-checked 16 Dec: 32 and 34 still reproduce; for 33, the entity description states the 500-row limit.

| # | Request | Detail |
|---|---|---|
| 32 | Expose the hours bought on block hour contracts | `describe_entity` on `ContractBlocks` returns `UNKNOWN_ENTITY`, and no field on `Contracts` holds the hours bought. `estimatedHours` is 0 on all 7 block contracts. Hours left cannot be worked out. The REST API has a `ContractBlocks` entity (from memory, needs checking). |
| 33 | Read ticket history for several tickets in one call | Autotask takes one ticket per query (see 31), so 1,803 tickets with a missed SLA target need 1,803 calls. There is also no next page: a ticket with more than 500 history rows shows only its newest 500. |
| 34 | Keep a page of results to a size the client can take | 30 of 31 `Tickets` pages with `limit` 100 were over 50 KB, up to 68.8 KB, with only the needed fields asked for. The Skills now use `limit` 70. A size limit on the server, with `hasMore` set, would remove the guess. 50 KB is the limit our Skills work to, not one the connector states. |

## Not MCP issues (left out of the report)

- Quick Job stuck at Running: 9 Dec recheck shows job `77de78b9` completed with Failure; DattoSize component stderr "Object reference not set to an instance of an object." Component problem. Oddity: `ranOn` equals `dateCreated` to the ms.
- `WEBHOOK_EXECUTION_ERROR` on nearly every alert action: tenant webhook setup.
- Automatic Disk Cleanup cancelling same-day runs: tenant policy.
- Alert pages of 100 at about 57,000 characters spilling to a file: Claude Code's output limit.

## REST cross-check (9 Dec)

Raw `GET /api/v2/...` on the same tenant, compared with MCP output. CAIT-B-DC1 device, audit, patch alert `cf9ecd14`, event-log alert `5ed01e09`; CAIT-AZ-SQL device (id 502248).

| # | Result |
|---|---|
| 1 | **Confirmed MCP bug.** REST `deviceType` is `{category: "Server", type: "Main System Chassis"}`. MCP returns `type` only. |
| 2 | **Confirmed MCP bug.** REST device has 35 keys, including `lastReboot`, `lastAuditDate`, `intIpAddress`, `extIpAddress`, `lastLoggedInUser`, `siteName`, `domain`, `softwareStatus`, `udf` (8 set on this device). MCP returns 10. |
| 3 | **Confirmed MCP bug.** REST `diagnostics` is empty too, but `alertContext` holds the detail. Patch: `@class: patch_ctx`, `result: 0x8024200b`, patch name and installer log in `info`. Event log: `logName: System`, `code: 6008`, `source: EventLog`, description, `triggerCount`. MCP drops `alertContext`. |
| 7, 15 | **Upstream, not MCP.** REST `lastSeen` for CAIT-AZ-SQL is also 3 Dec 09:28:01 UTC, with `lastAuditDate` 9 Dec 07:27:55 UTC. The MCP passes the value through. Report to Datto RMM, not the MCP repo. |
| 16 | **Confirmed MCP bug.** REST audit has `osInfo`. MCP has no OS section. |
| 17 | **Confirmed MCP bug.** REST audit `nics` carry `ipv4` and `ipv6`. MCP drops them. |
| 30 | **Confirmed MCP bug.** REST device `displayVersion` is `15.2.0.12507`, the agent version. MCP drops it. |

## Where to send

The repo README routes questions to Discord and security issues to `SECURITY.md`. GitHub issues are open (#30 was filed there). None of these are security issues.
