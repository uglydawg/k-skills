# Resolution Note Writer — known gaps

Version 0.3.0

- **Closing stays with the technician.** The Skill drafts the note and never changes a status.
- **Tickets closed by a monitor** often have no time entry and no note. They are flagged like any other; narrow the scope to a queue to leave them out.
- **Resolution text is not judged.** The script counts words; it cannot tell whether the text is right.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.2.0 read only and its figures were checked against the raw rows: one ticket completed since 12 December. Ranking and paging had too few rows to show anything. The changes in v0.3.0 come from that run. Its scripts were run again on the same rows; a full run of v0.3.0 is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Approval goes through the chat** and the connectors record the user's API key, not the person who approved.
