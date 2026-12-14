# Recurring Service Margin Check — known gaps

Version 0.2.0

- **Service bundles are not read.** Only single services on a contract are checked.
- **Labour is not included.** A service with a good margin can still lose money on support time.
- **Currencies are not converted.** With contracts in several currencies, do not add the totals together.
- **A cost of 0 that is correct** (an in-house service) is listed as not recorded.
- **The cost is what Autotask holds.** When a vendor price rose and nobody changed it there, the margin looks better than it is.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.1.0 read only and its figures were checked against the raw rows: 63 active contracts, 208 service lines, 125 of them with a cost. No line there was below cost, so that path has run on made-up rows only. The changes in v0.2.0 come from that run.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
