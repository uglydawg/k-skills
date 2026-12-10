# SLA Forensics — known gaps

Version 0.1.0

- **Time entry and contract** reads are requested for the official server.
- **SLA fields** exist only on tickets with an SLA.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
