# Billing Checks — known gaps

Version 0.3.0

- **Whether a contract exists is not checked.** For an entry without a contract the Skill does not look up whether the company has one the time belongs on.
- **Time only.** The connector does not give charges, expenses, rates, billing items or invoices. The answer says so every time.
- **People are not shown.** The table gives the ticket or project, not who logged the time. Role names cannot be read.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.2.0 read only and its figures were checked against the raw rows: 16 time entries of 2026, too few to test paging or a cut list. The changes in v0.3.0 come from that run. Its scripts were run again on the same rows; a full run of v0.3.0 is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
