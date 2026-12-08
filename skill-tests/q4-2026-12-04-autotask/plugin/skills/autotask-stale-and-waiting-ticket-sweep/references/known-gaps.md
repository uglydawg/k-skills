# Stale and Waiting Ticket Sweep — known gaps

Version 0.1.0

- **Notes cannot be posted by this Skill.** The public note tool cannot choose internal or customer-facing. This changes when it can; the Skill then gains a gated post.
- **Status names are per account.** Waiting statuses are recognised by words in the label. The Skill shows which statuses it matched; add words with the parameters when it misses one.
- **Last activity is what the ticket records.** A note, a status change or a time entry all count, so a ticket can look active without a reply to the customer.
- **Who spoke last needs the last note.** When it could not be read, the kind falls back to the status and owner, and Coverage says how many.
- **The read cap.** Above `max_tickets` the list is partial and Coverage says so; the ranking is then only over what was read.
- **Business hours are not modelled.** Days are calendar days. Open question: whether the business wants working-day counting.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
