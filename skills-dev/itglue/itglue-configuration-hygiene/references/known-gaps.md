# Configuration Hygiene — known gaps

Version 0.1.0

- **MAC lookups are one call each.** Open question: how many per run are acceptable. Default cap 200.
- **Required fields per type** are open. Default: computers and servers need a serial or a MAC.
- **The organisation to Datto RMM site mapping** may be missing; then matching is by MAC and serial across the account.
- **Reading only.** Fixing a configuration is a later, gated Skill.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
