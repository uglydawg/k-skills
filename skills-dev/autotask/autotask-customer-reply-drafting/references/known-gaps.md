# Customer Reply Drafting — known gaps

Version 0.1.0

- **Note visibility.** Choosing internal or customer-facing on a note is a requested Autotask tool. Until it exists, drafts are posted as internal notes only, or copied by the technician.
- **Who wrote a note** depends on the creator type the connector returns; when it is missing the ticket is counted as not known.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Approval goes through the chat** and the connectors record the user's API key, not the person who approved.
