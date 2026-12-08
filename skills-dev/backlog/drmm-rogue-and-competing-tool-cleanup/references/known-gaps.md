# Rogue and Competing Tool Cleanup — known gaps

Version 0.1.0

- **Installed is not running.** The connector cannot show whether a tool is running or in use. The Skill says so and leaves the call to the user.
- **The rule for leftover versus live shadow IT is the user's.** Open question from the scope, answered conservatively: only a product the user names counts as a leftover.
- **Second confirmation for removals.** The Skill asks for the tool name typed (and the hostname for servers) because a removal can end the MSP's own access. Open question: whether the product team wants this by default.
- **Catalogue matches names only.** 108 products, matched on the installed software name. The public tools give no process list and no network data, so executable names and domains are not used. A renamed or portable copy is not found. Anything else needs `extra_watch`. Add products by editing `scripts/catalogue.json`; the Skill never edits it.
- **Detection tested read-only on four test-tenant sites (102 devices), through the app's REST helper and not through the connector.** The connector flow and the removal step are untested.
- **Generic names can match too much.** Very short or common names were left out on purpose, and short names match as whole words. Check any odd match before acting on it.
- **Uninstallers differ per account and product.** Components exist for ConnectWise Control and Automate, N-able, Ninja, TeamViewer, LogMeIn, Splashtop and Naverisk; others are suggestions only.
- **Software list reads can time out** on large devices; the Skill reports the gap and counts the list as not read.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Components differ per account.** The Skill uses the account's names and variables; a missing Component means a plain-words suggestion.
- **Old Components can succeed without a result.** Stderr is read; "ran, no result" is reported.
- **Tool names differ by connector version.** v0.4.0 has `create_job` with a preview mode. Some servers expose `create_quick_job` without one: the Skill then builds the preview itself and still waits for the yes.
- **Approval goes through the chat** and the activity log shows the job, not the person who approved. See the Quick Job path.
- **One device per run.** By design for now.
- **Software and hardware data come from the audit**, which can take up to 24 hours to refresh. A manual Run audit on the device in the Datto RMM console refreshes it at once; the public API cannot start one and that will not change.
