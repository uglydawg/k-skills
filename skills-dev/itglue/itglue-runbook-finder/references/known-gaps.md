# Runbook Finder — known gaps

Version 0.1.0

- **Content search** is a requested IT Glue tool. Until it exists, the Skill matches titles only and says so; `content_match` is counted as not known.
- Each listed document carries its full content, so pages stay at 5.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
