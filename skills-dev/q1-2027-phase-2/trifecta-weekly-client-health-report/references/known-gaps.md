# Weekly Client Health Report — known gaps

Version 0.1.0

- **Scheduled runs** are requested across products; run on demand until then.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
