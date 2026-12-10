# Security Agent Recovery — known gaps

Version 0.1.0

- **Antivirus status values** differ by product; the mapping is in `references/rules.json` and is checked on the first live run.
- **EDR presence** comes from the software list, up to 24 hours old.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Runs depend on `drmm-run-quick-job`.** If it is not installed, the run request is shown for the user to paste there; nothing runs from this Skill.
