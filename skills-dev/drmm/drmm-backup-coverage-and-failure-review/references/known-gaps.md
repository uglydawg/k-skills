# Backup Coverage and Failure Review — known gaps

Version 0.1.0

- **No backup job results.** The connector has no backup status. The API's `BackupManagementContext` alert detail is not returned by `list_alerts`.
- **Host-level backup is invisible.** A virtual machine backed up by its host, or a cloud server backed up by snapshots (AWS EC2 on the test tenant), shows no agent.
- **Agent names are proposed.** Six were seen live; Veeam, Acronis, Cove, Axcient, Carbonite, ShadowProtect and the Linux `dattobd` name are not verified.
- **Long Linux and macOS lists.** Over 1000 packages per Linux device on the test tenant; these are usually "not confirmed".
- **Rate limits.** On the test tenant, 21 software lists in a row (Linux lists of 20 pages) hit `rate_limited`; 84 Windows server lists (one page each) took 90 seconds with no limit. Read one site or filter at a time.
- **No backup alerts in resolved history read.** 1000 resolved alerts on the test tenant had none, so resolved backup alerts are untested.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
