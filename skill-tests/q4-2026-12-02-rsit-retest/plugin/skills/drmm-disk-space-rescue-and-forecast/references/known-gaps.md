# Disk Space Rescue and Forecast — known gaps

Version 0.1.0

- **Not yet run against a live tenant.** Everything here comes from the Device Quick Look and Device Troubleshooter rules and the scope document. First live run is the acceptance test.
- **The forecast is thin.** Disk alerts carry no level, so the audit is normally one data point. A days-to-full figure needs either levels in alert `diagnostics` or the account's predicted-disk-full monitor. Without them the Skill ranks on free space and alert history. Decided 29 Oct 2026: the report goes ahead without a forecast (best effort). The monitor is mentioned as the way to get one, never required.
- **Audit lag, up to 24 hours, and no way to start an audit through the API.** Free space in the audit can take up to 24 hours to show a cleanup. A manual Run audit on the device in the Datto RMM console refreshes it at once, but the public API cannot start one (owner, 29 Oct 2026). The verify step therefore offers a live re-run of Get Largest Files and Folders right away, and tells the user to use Run audit in the console or look again after 24 hours. This is a standing limit, not a request: the Datto RMM team will not deliver an audit trigger because of back-end constraints. Not yet measured on a live tenant.
- **No account-wide disk query.** `list_devices` rows omit disk detail, so each device costs one `get_device_audit` call. The Skill caps a run at `max_devices` and asks for sites first. Ask for the product team: a filtered device read with volume free space.
- **The account's filters decide how well the account scope narrows.** Without a low-disk filter the Skill has to read audits one by one.
- **Components differ per account.** Older Disk Cleanup and DattoSize versions have other variable names (seen live: `TEMPS`, `PREFETCH`, `SoftwareDistribution`; `Drive`, `Threshold`). The Skill uses the account's own definition and says when it differs from the ComStore one. A missing Component means a suggestion in words only.
- **Old Components can succeed without a result.** The Skill reads stderr and reports "ran, no result".
- **Long scans.** Folder-size scans on a full server take minutes. In a chat with no timer, the user replies "check".
- **Tool names differ by connector version.** v0.4.0 has `create_job` with a preview mode. Some servers expose `create_quick_job` without one: the Skill then builds the preview itself and still waits for the yes.
- **Approval goes through the chat.** See the Quick Job path. Server-team ask: elicitation on `create_job`.
- **Audit of who approved.** The activity log shows the job, not the person who said yes.
- **Windows only** for the two Components. Macs and Linux get the ranking and suggestions.
- **One device per run.** By design for now.
- **Disk Cleanup is not reversible.** Deleted files do not come back. Recycle Bin stays off unless the user asks.
- **No virtual disk extension.** For a VM it is outside RMM; the Skill says so.
