# Close-out Sweep — known gaps

Version 0.1.1

- **Closing tickets is not a public tool.** The Skill adds a note; closing waits for the Autotask team.
- **Resolved alerts are capped per device.** Evidence of recurrence is partial and Coverage says so.
- **The proof line is fixed to one sentence per type.** Open question: the proof wording the business wants in each ticket note.
- **A cap on items per batch** is a default of 20. Open question: the right number.
- **Finding the ticket from the alert** depends on how the integration names tickets; items without a found ticket are alert-only.
- **This is not a Quick Job.** It is a gated batch of API writes, so the Quick Job path does not apply; the approval above does.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Approval goes through the chat** and the connectors record the user's API key, not the person who approved.
