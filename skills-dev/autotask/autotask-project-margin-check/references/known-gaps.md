# Project Margin Check — known gaps

Version 0.2.0

- **No actual cost or margin.** The connector gives estimates and actual hours, not project charges, expenses or invoiced revenue.
- **Estimates of 0** count as not filled in, so hours against estimate and planned margin are not known.
- **Reads and scripts checked, not the whole Skill.** On 13 Dec 2026 the reads and both scripts ran read only on a demo tenant. A full run by an assistant, with its answer checked, is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
