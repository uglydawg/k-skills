# Office Update Channel Check — known gaps

Version 0.1.0

- **Read Office channel** is a requested Datto RMM tool; until then channel is not known and only the build is checked.
- **Software lists** come from the audit, up to 24 hours old.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
