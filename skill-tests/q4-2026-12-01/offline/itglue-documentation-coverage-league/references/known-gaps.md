# Documentation Coverage League — known gaps

Version 0.1.0

- **Which organisations count** (active only?) is open from the scope. Default: active only, switchable.
- **Page and time budget across all organisations.** A large account may not finish in one run; the Skill reads what it can, marks the rest partial and prints the coverage line.
- **Counts, not quality.** Nothing here judges whether a document is any good.
- **Documents list size.** Page size is capped to stay under about 50 KB per tool result.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
