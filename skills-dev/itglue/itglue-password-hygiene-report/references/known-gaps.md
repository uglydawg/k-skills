# Password Hygiene Report — known gaps

Version 0.1.0

- **Password metadata** is a requested IT Glue tool. The Skill must never call a tool that returns the password value.
- **Check against the 29 Oct 2026 roadmap rule "no password Skills"**: this draft reads metadata only; the Skill owner decides whether it stays in the 50.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
