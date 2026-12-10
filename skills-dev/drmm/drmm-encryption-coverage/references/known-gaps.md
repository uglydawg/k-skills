# Encryption Coverage — known gaps

Version 0.1.0

- **Read encryption** is a requested Datto RMM tool. Until it exists the Skill needs a UDF filled by a Component; without one every device is not known.
- **UDF content is customer data**; only the state is read, anything key-like is redacted.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
