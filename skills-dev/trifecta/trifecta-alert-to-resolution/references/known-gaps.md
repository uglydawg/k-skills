# Alert-to-Resolution — known gaps

Version 0.1.0

- **Autotask to Datto RMM device mapping** is requested across products; until then the ticket is found by number in the alert or by hostname in the title.
- **Close a ticket** is a requested Autotask tool; until then the note is posted and the technician closes the ticket.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Runs depend on `drmm-run-quick-job`.** If it is not installed, the run request is shown for the user to paste there; nothing runs from this Skill.
