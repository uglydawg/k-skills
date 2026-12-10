# Patch Failure Recovery — known gaps

Version 0.2.0

- **Not yet run against a live tenant.** Cause rules come from Patch Posture and the Device Troubleshooter. First live run is the acceptance test.
- **The result shows only after the next patch cycle.** The Skill hands back a re-check: the user replies "check" after the next window. No timer in chat.
- **No per-device patch list through some endpoints.** `list_patches` is the source; if it is unavailable the Skill works from patch alerts and status only and says so.
- **Result codes live in alert text.** Patch alerts give the code and patch name only in `diagnostics`. Resolved alerts are capped at 50 per device, so a busy device may show a short history.
- **Few codes are explained.** Four are. Everything else is shown raw and handed to a technician. Open question from the scope: which further causes belong in the first release.
- **Servicing corruption needs the path.** Event 55 on `Ntfs` is a signal only when the alert names a path under `\Windows\servicing` or `\Windows\WinSxS`.
- **Windows Check can run up to an hour.** Run Quick Job handles the wait. CHKDSK at next restart (`usrFixIssues` 2) is never proposed without the user asking.
- **Components differ per account.** The Skill uses the account's names and variables; a missing Component means a plain-words suggestion.
- **Old Components can succeed without a result.** Stderr is read; "ran, no result" is reported.
- **Overlaps the Device Troubleshooter's patch playbook.** The Troubleshooter handles a wider fault on one device; this Skill goes deeper on patches.
- **Runs go through Run Quick Job.** This Skill writes run requests and never runs a job itself. The preview, the approval in chat, tool names per connector version and the job record are Run Quick Job's (see its known gaps). If the host cannot open another Skill, the user pastes the request into Run Quick Job.
- **One device per run request.** By design for now.
