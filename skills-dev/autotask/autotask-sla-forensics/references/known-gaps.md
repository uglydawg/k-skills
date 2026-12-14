# SLA Forensics — known gaps

Version 0.3.0

- **Tickets without an SLA** are not read, only counted.
- **History is read for missed tickets only**, up to `max_history`. Beyond that, the reassigned and reopened flags are not known.
- **Hours are clock hours**, not the SLA's business hours.
- **Bulk clean-ups show as misses.** Old tickets closed in one go miss every target; the missed-by hours show it.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.2.0 read only and its figures were checked against the raw rows: 3,043 tickets completed in November 2026, 1,803 of them with a missed target. The changes in v0.3.0 come from that run. Its scripts were run again on the same rows; a full run of v0.3.0 is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
