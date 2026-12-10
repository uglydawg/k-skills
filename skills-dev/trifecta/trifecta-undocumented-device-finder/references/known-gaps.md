# Undocumented Device Finder — known gaps

Version 0.1.0

- **Flexible assets** are a requested IT Glue tool; until then server runbooks are not known.
- **Matching** uses serial then hostname; renamed devices may show as undocumented.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
