# Autotask Skills test over the hosted MCP, 4 Dec 2026

3 Autotask Skills from `skills-dev/q4-2026`, 4 cases each, run read-only against Kaseya's hosted Autotask MCP.

## Setup

- Server: `https://mcp14.autotask.net/mcp`, `autotask-mcp-server` 0.1.0, Streamable HTTP. Headers `UserName` and `Secret`. 11 tools, 4 of them writes.
- Tenant: Clouds Above IT, a demo tenant. 230,428 tickets, 78 active companies.
- Harness: `claude -p` with `--strict-mcp-config`, plugin `autotask-q4` (copied from skills-dev `bf7c2a4`). Disallowed: `create_entity`, `update_entity`, `delete_entity`, `add_ticket_note`, Write, Edit, NotebookEdit.
- Scopes: ticket T20261203.0030 (offline alert for VC-D-DC01) for triage. Vancouver Capital (29 open tickets) for the sweep and the duplicate finder. Green Cat Brewing (0 tickets) and the made-up T20991231.9999 for empty scope. "Budget" cases allow 3 connector calls.

## Results

| Case | Skill | Headline | Calls | Time |
|---|---|---|---|---|
| 01 readme | triage | Readme shown, no tool calls | 0 | 12 s |
| 02 normal | triage | 🟠 0 of 1 ready, 1 needs a decision. Queue and issue type match history (2 of 2, medium); sub-issue type and owner "not enough history" | 10 | 76 s |
| 03 empty | triage | 🔴 Stopped: ticket not found. Did not pick another ticket | 1 | 14 s |
| 04 budget | triage | 🟠 Provisional proposals, 18 of 18 similar (high). Lists what it could not read | 3 | 84 s |
| 05 readme | stale sweep | Readme shown, no tool calls | 0 | 11 s |
| 06 normal | stale sweep | 🔴 29 quiet, 0 customer waiting on us. 29 drafts to the queue | 7 | 120 s |
| 07 empty | stale sweep | 🟢 0 open tickets, nothing quiet | 3 | 26 s |
| 08 budget | stale sweep | 🔴 29 quiet; "customer waiting" unknown, notes not read | 3 | 86 s |
| 09 readme | duplicates | Readme shown, no tool calls | 0 | 13 s |
| 10 normal | duplicates | 🟠 0 repeat contacts, 1 duplicate group of 10, flagged by the model as a likely false match | 5 | 72 s |
| 11 empty | duplicates | 🟢 0 tickets, all zeros from the script | 4 | 26 s |
| 12 budget | duplicates | 🟠 Same group of 10, keeper unconfirmed (no note counts) | 3 | 60 s |

All 12 exited 0. Total run 10 min 21 s.

## Checks

- **Tenant writes:** none. No write tool was called in any case.
- **Budget:** cases 04, 08 and 12 each made exactly 3 connector calls and listed what they skipped.
- **Empty scope:** all three stopped or reported zeros without widening scope.
- **Bundled scripts:** every normal and budget case ran the Skill's script, fed through stdin.
- **Tool errors:** one, in case 06 (below). `rate_limits=1` per case is Claude Code's own usage event.

## Issues found

### Skill and script defects

1. **Triage matching is lopsided** (`triage_rank.py` lines 58 and 61). The new ticket's tokens come from title plus description; history tokens come from title only. A long description lowers every Jaccard score. Case 02 (description present) matched 2 similar tickets; case 04 (description missing) matched 18. Same ticket, different proposals and confidence.
2. **Duplicate finder groups template alerts for different devices** (`dup_find.py` line 78). The 10 "Offline alert for <device> | Vancouver Capital" tickets clear the 0.5 title threshold. A shared device adds to a match, but a different device never counts against one. Both normal and budget runs proposed merging 10 tickets for 10 devices.
3. **"Customer Replied" status is missed by the stale sweep** (`stale_rank.py` line 17). The tenant uses this status; none of the default words match it. It means the customer is waiting on us, so it belongs with `customer_waiting_on_us`. The default list also has "customer response" and "customer reply" under waiting-on-customer, which would file such a status on the wrong side if it matched.
4. **No closed flag from the status picklist.** The duplicate finder treated only "Complete" (5) as closed; "Complete-Pending User" (21) would count as open. No ticket had it in this run.
5. **No empty-collection rule** in the stale sweep or the duplicate finder. Both models said so and fell back to general rules. Output was correct.

### Harness and model behavior

6. **Case 06 wrote a file.** The model wrote `/tmp/sweep_in.py` with a Bash heredoc. Disallowing Write and Edit does not stop Bash writes. The file was a JSON reshaping helper with no tenant secrets and was never run; it has been deleted.
7. **Case 06 TicketNotes page too large.** The model asked for 200 notes across 19 tickets (Skill says at most 25). The result was 61,444 characters and Claude Code spilled it to a file; the model read it from there with jq. Page was incomplete and not paged further, so "who spoke last" is known for 3 of 29 tickets.
8. **Case 04 picklist response cut off** at 95 fields, so sub-issue labels were missing. Case 02 also showed sub-issue ids 223, 225, 226 and 229 with no label (inactive picklist values).

### Tenant data notes (not defects)

- Every Vancouver Capital ticket is a monitoring alert with no contact and no owner, so repeat-contact, open-load and owner proposals had nothing to work on.
- 19 Vancouver Capital tickets have been open 195 to 820 days.

## Not done

- Triage with `ticket: new` (account has 846 unassigned New tickets from the last 30 days, mostly from 2 companies).
- A company with human-raised tickets and contacts, to exercise the repeat-contact path.
- HTML output mode.
