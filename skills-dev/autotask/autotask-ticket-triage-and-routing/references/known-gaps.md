# Ticket Triage and Routing — known gaps

Version 0.1.0

- **Picklists differ per account.** Every run reads them first; a picklist that cannot be read ends the run.
- **Similarity is by words.** The script compares title and description words and the linked device. A ticket described in different words from earlier ones finds less history.
- **A new customer has no history.** The Skill says so and proposes nothing rather than borrowing from other customers.
- **Owner proposals ignore workload and leave.** Only who fixed similar tickets is known. Open question: whether to read open ticket counts per owner.
- **The urgency word list is short on purpose** and adds only a priority step, never a jump. Open question: the list the business wants as default.
- **Writes go through `autotask-guarded-changes`.** This Skill does not apply anything.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
