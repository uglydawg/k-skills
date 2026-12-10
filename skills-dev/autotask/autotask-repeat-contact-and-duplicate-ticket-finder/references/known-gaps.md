# Repeat Contact and Duplicate Ticket Finder — known gaps

Version 0.1.0

- **Merge is not a public tool.** The Skill proposes; a technician merges in Autotask.
- **Wording is the only similarity measure.** Titles that describe the same issue in different words are missed; very short titles can match too much. Adjust `similarity`.
- **Contacts can be missing.** Tickets raised by monitoring have no contact and are not counted as repeats; Coverage says how many.
- **Filterable fields are set per tenant.** If a filter on contact or device is refused, the Skill reads the schema and says what the account allows; it never treats a refusal as zero rows.
- **Resolved tickets are read for the window only.** A repeat that spans longer than `window_days` is not found.
- **Cross-customer repeats are out of scope.** One customer's data never informs another's; recurring problems across customers belong to a separate Skill.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
