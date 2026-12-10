# Account Change and Activity Audit — known gaps

Version 0.2.0

- **No actor on job, patch and agent rows.** `actor` is on `entity: USER` rows and on `remote.jrto` device rows only. Who started a job or a patch run cannot be read from the log on the test tenant.
- **Remote sessions are logged twice.** A `web.remote.rto` user row and a `remote.jrto` device row at the same second. The script pairs them by actor and second; a pair a second apart would count twice. Session length and end are not in the log.
- **Oldest rows first.** A read that stops at the page cap drops the newest rows (MCP-BUGS 23). The hours read are printed every time.
- **Summary cut at about 200 characters.** Fields after the cut, such as target names and policy details, are lost.
- **No user or site parameter.** User and site views are kept from an account-wide read after the fact.
- **Review list is keyword matching.** The full set of activity actions is not documented. Terms are proposed defaults and need the owner's review.
- **User rows only account-wide.** On the test tenant, logins and API key rows appeared in account-wide reads, not in device or filter reads.
- **Overlaps Device Timeline** (one device's history) and **Morning Pulse** (overnight only). This Skill covers the account and any window.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
