# Timesheet Gap Check — known gaps

Version 0.2.0

- **Time-off requests cannot be read.** The connector does not offer them. Leave shows only when it is a time entry.
- **The holiday calendar is not read.** Holidays are missing days until they are named in `holidays`.
- **Part-time patterns are not known.** Someone who works three days a week shows two missing days. Use `workdays` with `people` to check them apart.
- **Who logs time is a guess.** Someone who stopped logging more than 28 days ago is only in the count of people without any entry.
- **Timesheet submission is not checked.** The Skill sees entries, not whether the timesheet was submitted.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.1.0 read only and its figures were checked against the raw rows: 1 to 13 December 2026, 232 active accounts. Only 2 people there log time, so a team-wide result has run on made-up rows only. The changes in v0.2.0 come from that run.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
