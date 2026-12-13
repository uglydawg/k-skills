# SLA Forensics — known gaps

Version 0.2.0

- **Tickets without an SLA** are not read. Say how many completed tickets that leaves out (`count_entities` on Tickets with the same dates).
- **History is read for missed tickets only**, up to `max_history`. Beyond that, the reassigned and reopened flags are not known.
- **Hours are clock hours**, not the SLA's business hours.
- **Bulk clean-ups show as misses.** Old tickets closed in one go miss every target; the missed-by hours show it.
- **Reads and scripts checked, not the whole Skill.** On 13 Dec 2026 the reads and both scripts ran read only on a demo tenant. A full run by an assistant, with its answer checked, is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
