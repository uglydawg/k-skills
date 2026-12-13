# Timesheet Gap Check — known gaps

Version 0.1.0

- **Time-off requests cannot be read.** The connector does not offer them. Leave shows only when it is a time entry.
- **The holiday calendar is not read.** Holidays are missing days until they are named in `holidays`.
- **Part-time patterns are not known.** Someone who works three days a week shows two missing days. Use `workdays` with `people` to check them apart.
- **Who logs time is a guess.** Someone who stopped logging more than 28 days ago is only in the count of people without any entry.
- **Timesheet submission is not checked.** The Skill sees entries, not whether the timesheet was submitted.
- **Reads and script checked, not the whole Skill.** On 13 Dec 2026 the reads and the script ran read only on a demo tenant: 232 active people, and two windows in November and December 2026 with few entries. A full run by an assistant, with its answer checked, is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
