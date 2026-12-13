# Billing Checks — known gaps

Version 0.2.0

- **Time only.** The connector does not give charges, expenses, rates, billing items or invoices. The answer says so every time.
- **People are not shown.** The table gives the ticket or project, not who logged the time. Role names cannot be read.
- **Reads and scripts checked, not the whole Skill.** On 13 Dec 2026 the reads and both scripts ran read only on a demo tenant. A full run by an assistant, with its answer checked, is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
