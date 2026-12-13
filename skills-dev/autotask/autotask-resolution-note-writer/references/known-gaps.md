# Resolution Note Writer — known gaps

Version 0.2.0

- **Closing stays with the technician.** The Skill drafts the note and never changes a status.
- **Tickets closed by a monitor** often have no time entry and no note. They are flagged like any other; narrow the scope to a queue to leave them out.
- **Resolution text is not judged.** Any text in the field counts as recorded, even one word.
- **Reads and scripts checked, not the whole Skill.** On 13 Dec 2026 the reads and both scripts ran read only on a demo tenant. A full run by an assistant, with its answer checked, is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Approval goes through the chat** and the connectors record the user's API key, not the person who approved.
