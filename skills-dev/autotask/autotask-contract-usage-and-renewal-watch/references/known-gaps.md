# Contract Usage and Renewal Watch — known gaps

Version 0.3.0

- **Hours bought cannot be read.** The connector does not give contract blocks. Usage is worked out from the contract's estimated hours or the user's figure.
- **A replacement contract is not recognised** unless Autotask links it as the renewal. The old one is then still flagged.
- **Hours used are hours worked**, not hours to bill, counted from the contract's start. An account that buys a new block each month has to give the total bought since the start.
- **Retainer and Per Ticket balances** are not checked.
- **Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.2.0 read only and its figures were checked against the raw rows: 63 active contracts, 18 flagged on their end date. The hours bought are not known on any of the 7 block contracts there, so usage has run on made-up rows only. The changes in v0.3.0 come from that run. Its scripts were run again on the same rows; a full run of v0.3.0 is still to do.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
