# Device Job History Review — known gaps

Version 0.1.0

- **Device job history** is a requested Datto RMM tool. Until then the account-wide activity log is filtered to the device, which may return few entries and can time out.
- **Job output** (stdout) is not retrievable on every server version.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
