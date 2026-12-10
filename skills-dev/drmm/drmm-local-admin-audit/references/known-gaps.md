# Local Admin Audit — known gaps

Version 0.1.0

- **Read local admins** is a requested Datto RMM tool; until then a UDF filled by a Component is needed.
- **Domain groups** inside the local admins group are counted as one entry.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
