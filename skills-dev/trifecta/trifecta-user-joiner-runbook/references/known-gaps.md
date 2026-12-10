# User Joiner Runbook — known gaps

Version 0.1.0

- **Entra ID and Microsoft 365** are requested across products.
- **IT Glue writes** are requested from the IT Glue team; contact records are drafts.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Runs depend on `drmm-run-quick-job`.** If it is not installed, the run request is shown for the user to paste there; nothing runs from this Skill.
