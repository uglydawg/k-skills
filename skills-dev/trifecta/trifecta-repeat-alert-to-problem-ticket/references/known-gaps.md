# Repeat Alert to Problem Ticket — known gaps

Version 0.1.0

- **Device job history** is a requested Datto RMM tool; until then fixes between repeats are not known.
- **Device mapping** across products is requested; tickets are found by alert ticket number.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Approval goes through the chat** and the connectors record the user's API key, not the person who approved.
