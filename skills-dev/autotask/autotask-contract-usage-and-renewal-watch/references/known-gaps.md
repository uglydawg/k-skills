# Contract Usage and Renewal Watch — known gaps

Version 0.2.0

- **Hours bought cannot be read.** The connector does not give contract blocks. Usage is worked out from the contract's estimated hours or the user's figure.
- **Hours used are hours worked**, not hours to bill, counted from the contract's start. An account that buys a new block each month has to give the total bought since the start.
- **Retainer and Per Ticket balances** are not checked.
- **Reads and scripts checked, not the whole Skill.** On 13 Dec 2026 the reads and both scripts ran read only on a demo tenant. A full run by an assistant, with its answer checked, is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
