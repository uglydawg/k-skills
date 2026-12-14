# Customer Reply Drafting — known gaps

Version 0.3.0

- **Visibility is the technician's choice.** The note tool takes `internal` or `shared`. The Skill names the visibility with each draft; a `shared` note is visible to the customer.
- **Replies that arrive by email** may carry no contact on the note. Then only the ticket status shows that the customer replied, and the waiting time is counted from the ticket's last activity.
- **No SLA, no due time.** A ticket without an SLA has no first response due time and is counted as not known for that flag.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.2.0 read only and its figures were checked against the raw rows: 332 open tickets, all alerts without a contact. No customer message was waiting there, so a real reply draft is not tested on live data. The changes in v0.3.0 come from that run. Its scripts were run again on the same rows; a full run of v0.3.0 is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Approval goes through the chat** and the connectors record the user's API key, not the person who approved.
