# Network Discovery and Unmanaged Device Finder — known gaps

Version 0.1.0

- **Network discovery and AD lists** are requested Datto RMM tools; until then only network devices Datto RMM already lists are read and unmanaged computers are not known.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
