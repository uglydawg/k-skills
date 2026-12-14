# Project Margin Check — known gaps

Version 0.3.0

- **No actual cost or margin.** The connector gives estimates and actual hours, not project charges, expenses or invoiced revenue.
- **Estimates of 0** count as not filled in, so hours against estimate and planned margin are not known.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.2.0 read only and its figures were checked against the raw rows: 49 open projects, none over its estimate and one with a known planned margin, so the budget flags have run on made-up rows only. The changes in v0.3.0 come from that run. Its scripts were run again on the same rows; a full run of v0.3.0 is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
