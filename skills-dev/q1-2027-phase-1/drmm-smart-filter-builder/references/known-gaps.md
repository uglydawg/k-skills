# Smart Filter Builder — known gaps

Version 0.1.0

- **Create a filter** is a requested Datto RMM tool; until it exists the Skill shows the criteria to enter in the console.
- **Field names** in the console filter editor differ from API names; the criteria table names both.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
