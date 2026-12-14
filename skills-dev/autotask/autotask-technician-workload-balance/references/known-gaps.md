# Technician Workload Balance — known gaps

Version 0.2.0

- **Leave and shifts are not known.** The connector does not offer time-off requests or appointments.
- **Tickets are counted, not weighed.** Ten password resets count the same as ten outages.
- **Secondary resources are not counted.** Work shared with a second person shows only at the primary owner.
- **Task hours depend on project upkeep.** Remaining hours and end dates that nobody maintains give a wrong picture; overdue hours are shown apart for that reason.
- **Service calls are not included.** Their link to tickets cannot be read with the connector.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.1.0 read only and its figures were checked against the raw rows: 332 open tickets and 631 open tasks. No open ticket there had an owner, so the comparison between ticket owners has run on made-up rows only. The changes in v0.2.0 come from that run.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
