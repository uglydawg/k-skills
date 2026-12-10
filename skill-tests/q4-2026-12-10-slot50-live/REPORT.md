# Live test: drmm-account-change-and-activity-audit v0.1.0

10 Dec 2026 · test tenant · read only · window 9 Dec 17:34:46 to 10 Dec 17:34:46 UTC (24 h)

User names are replaced with user1..user8. Raw pages were kept outside the repo (they hold emails and source IPs).

## Calls

| # | Scope | Pages | Rows | Complete |
|---|---|---|---|---|
| 1 | `account_wide`, through Claude's MCP tool | 1 | 50 | no (nextCursor) |
| 2 | `account_wide`, paged over the same MCP endpoint by a script | 3 (50, 50, 25) | 125 | yes |
| 3 | `device_uid` CAIT-AZ-SQL | 1 | 4 | yes |

Page 1 of call 2 matched call 1 row for row.

## Script result (call 2)

- Window read 24.0 of 24.0 hours. 125 rows: 89 device, 36 user. All 125 summaries cut at 201 characters.
- 8 users. user1 had 25 rows: 16 remote sessions, 4 patch policy edits (`policy.edit.and.push.changes`), 3 alert resolves, 1 manual patch (`device.patch.device`), 1 login. The other 7 users only logged in, except user2 (2 remote sessions).
- Review list after the fix below: 18 remote sessions by 2 users on 5 devices (CAIT-AZ-FS1 5, CAIT-AZ-FS02 4, CAIT-AZ-DC01 4, CAIT-AZ-SQL 3, NORLAB-DC01 2).
- Actions: `agent.offline_task` 38, `job.deployment` 21, `remote.jrto` 18, `web.remote.rto` 18, `account.login` 9, patch policy rows 9, `patch.run` 3, `monitor.resolve.alert` 3, `account.logout` 1, `device.patch.device` 1.
- No IP address in the output.

## Findings

1. **Remote sessions are logged twice** (fixed). Each session is a USER `web.remote.rto` row and a DEVICE `remote.jrto` row with the same actor and second. v0.1.0 flagged both: "36 actions to review" for 18 sessions. The script now flags the DEVICE row only and reports `remote_session_rows_merged` (18). New unit test.
2. **Device rows can carry `actor`** (docs fixed). `remote.jrto` rows have it; v0.1.0 said only USER rows do. Job, patch and agent rows still have none. Rule 9, the tool notes, readme and known gaps updated.
3. **Remote-session action names found:** `web.remote.rto` (USER, detail has technician and session type, e.g. Console) and `remote.jrto` (DEVICE). The `remote` term catches both.
4. **Changes not on the review list.** Four patch policy edits, three alert resolves and one manual patch run by user1 did not match any review term. They are listed under users and all actions. Open question: add `policy`/`edit` to the default terms?
5. **Remote sessions dominate the review list.** 18 of 18 flagged rows are routine technician sessions. Open question: move remote sessions to their own section and keep the review list for API keys, user, role and policy changes?
6. **Not strictly oldest first.** 9 back-steps within the 125 rows, up to 47 minutes. When a read stops at the page cap, the newest row read can be later than the true edge of coverage. One row (17:31:12) is 3.5 minutes before `time_from`.
7. **Malformed actor** on one login row: the email appears doubled (`name.namename.name@domain@domain` pattern). Server-side; the summary's `user.email` is correct. For MCP-BUGS.
8. **Device scope has no USER rows.** CAIT-AZ-SQL returned its 3 `remote.jrto` rows (with actor) and 1 agent task, but not the USER `web.remote.rto` rows. Matches the parameter note.
9. **Large reads.** The Skill passes raw rows to the script through Claude. 125 rows is about 60 KB of JSON; 10 pages (500 rows) would be about 250 KB of tool output in context. Not tested through Claude Desktop, where results over about 50 KB fail.

## Not done

- A full run through Claude with the SKILL.md (banner and page 1 were done that way; the other pages were fetched by script).
- Filter scope, the readme, `actor` and `html` parameters.

## v0.2.0 rerun on the same rows

Owner decisions: remote sessions get their own section; `policy.edit` is a default review term; `remote` is not.

- Review list: 4 rows, all `policy.edit.and.push.changes` by user1 (4 patch policies).
- Remote sessions: 18 by 2 users. user1 16 on 4 devices, user2 2 on 1 device. Devices: CAIT-AZ-FS1 5, CAIT-AZ-DC01 4, CAIT-AZ-FS02 4, CAIT-AZ-SQL 3, NORLAB-DC01 2.
- `remote_session_rows_merged`: 18.
