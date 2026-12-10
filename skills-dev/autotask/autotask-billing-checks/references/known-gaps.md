# Billing Checks — known gaps

Version 0.1.0

- **Time entry, contract, project and expense** reads are requested for the official Autotask server; the autotask-mcp tool set lists them today.
- Resource names are not shown; the role is.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
