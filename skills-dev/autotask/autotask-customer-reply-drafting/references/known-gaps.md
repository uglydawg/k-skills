# Customer Reply Drafting — known gaps

Version 0.2.0

- **Visibility is the technician's choice.** The note tool takes `internal` or `shared`. The Skill names the visibility with each draft; a `shared` note is visible to the customer.
- **Replies that arrive by email** may carry no contact on the note. Then only the ticket status shows that the customer replied, and the waiting time is counted from the ticket's last activity.
- **No SLA, no due time.** A ticket without an SLA has no first response due time and is counted as not known for that flag.
- **Reads and scripts checked, not the whole Skill.** On 13 Dec 2026 the reads and both scripts ran read only on a demo tenant. A full run by an assistant, with its answer checked, is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Approval goes through the chat** and the connectors record the user's API key, not the person who approved.
