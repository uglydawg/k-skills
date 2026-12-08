# Reboot Debt Finder — known gaps

Version 0.1.0

- **Not yet run against a live tenant.** Rules come from Patch Posture, Morning Pulse and the Device Troubleshooter. The first live run is the acceptance test.
- **No restart time and no "waiting since".** The v0.4.0 connector has `rebootRequired` and `patch.status: RebootRequired`, not when the restart became pending or when the device last restarted. "No restart in 30+ days" comes from the `Reboot > 30 days` filter, if the account has it. Otherwise the Skill ranks without ageing and says so. Age of the oldest open patch alert is the only date evidence.
- **The maintenance window is not in the data.** The Skill takes it from the user in plain words and never assumes it. Open question: whether site settings or policies can give it later.
- **Servers need the hostname typed.** By design. Open question from the scope: whether servers need an extra warning beyond the bold line.
- **The restart flag may lag.** After a restart the record can show the old flag until the device reports in again. The Skill states when the record was read and offers a second look.
- **A restart job can end with the device going offline.** The Skill reports "job sent, device restarting" and checks the device later. It does not call that a failure.
- **Component names and variables differ per account.** The Skill uses the account's definitions. Without Reboot if Required, Shutdown-Reboot Device or the toast Component, it gives a plain-words suggestion only.
- **Windows first.** The three Components are [WIN]. Other devices are ranked and listed with a suggestion only.
- **Tool names differ by connector version.** v0.4.0 has `create_job` with a preview mode. Some servers expose `create_quick_job` without one: the Skill then builds the preview itself and still waits for the yes.
- **Approval goes through the chat** and the activity log shows the job, not the person who approved. See the Quick Job path.
- **One device per run.** By design for now.
