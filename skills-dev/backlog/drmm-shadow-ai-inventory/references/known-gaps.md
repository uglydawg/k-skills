# Shadow AI Inventory — known gaps

Version 0.1.0

- **The catalogue needs upkeep and an owner.** Open question from the scope: who owns it and how often it is updated. Starting list of 15 tools.
- **Installed is not used.** Nothing in the data shows use.
- **Output as an AI-use summary per customer** is included as a short paragraph per customer. Open question: the format the business wants.
- **Browser-based AI tools** (a website in a browser) are not software and are not found.
- **Software lists come from the audit**, up to 24 hours old; the public API cannot start an audit.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
