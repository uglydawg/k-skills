# Client Environment Review — known gaps

Version 0.1.0

- **Overlap** with the installed `itglue-organization-overview` and `itglue-environment-review` Skills is to reconcile before release.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
