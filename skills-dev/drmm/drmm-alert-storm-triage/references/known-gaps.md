# Alert Storm Triage — known gaps

Version 0.1.0

- **50-alert cap per device** is in place until the Datto RMM team lifts it; counts at the cap are "at least".
- Per-device counts come from the script's groups.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
