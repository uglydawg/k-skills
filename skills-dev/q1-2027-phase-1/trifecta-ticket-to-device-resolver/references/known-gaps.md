# Ticket-to-Device Resolver — known gaps

Version 0.1.0

- **Autotask to Datto RMM device mapping** is requested across products; until then the signals above stand in, and the answer says how strong the match is.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
