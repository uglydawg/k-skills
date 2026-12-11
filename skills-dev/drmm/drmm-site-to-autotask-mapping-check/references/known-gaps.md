# Site-to-Autotask Mapping Check — known gaps

Version 0.1.0

- **No Autotask read.** Company IDs are not checked against Autotask; a deleted or inactive company is not found.
- **Stored company name echoes the site.** On the test tenant `_enhanced.autotaskCompanyName` matched the site name on every site read, so `names` may rarely find anything. Its source is not documented.
- **Name matching is text only.** "Acme" and "Acme Miami Branch" score low and are not paired; a renamed or abbreviated site is missed.
- **One call per site with `names` on.** Large accounts are slow; leave it off for a first pass.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
