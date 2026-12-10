# Shadow AI Inventory — known gaps

Version 0.2.0

- **The catalogue needs upkeep and an owner.** Open question from the scope: who owns it and how often it is updated. 18 tools plus the built-in Copilot as of 9 Dec 2026.
- **Installed is not used.** Nothing in the data shows use.
- **No AI-tool filter exists by default,** and the API shows filter names, not criteria. Narrowing by filter needs a custom software filter the user confirms. Without one, every device costs 1 to 3 calls, so large scopes are read by site under a cap.
- **Built-in Copilot is recognised by its exact name.** A Microsoft 365 Copilot app or a renamed Copilot build would need a catalogue entry.
- **Software rows have a name and a version only.** No publisher, install date or install path, so two products with similar names can only be told apart by the catalogue.
- **Output as an AI-use summary per customer** is included as a short paragraph per customer. Open question: the format the business wants.
- **Browser-based AI tools** (a website or a browser extension) are not in the software list and are not found.
- **Software lists come from the audit**, up to 24 hours old; the public API cannot start an audit.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
