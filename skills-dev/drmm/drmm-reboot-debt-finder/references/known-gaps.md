# Reboot Debt Finder — known gaps

Version 0.2.0

- **Not yet run against a live tenant.** Rules come from Patch Posture, Morning Pulse and the Device Troubleshooter. The first live run is the acceptance test.
- **No restart time and no "waiting since".** The v0.4.0 connector has `rebootRequired` and `patch.status: RebootRequired`, not when the restart became pending or when the device last restarted. "No restart in 30+ days" comes from the `Reboot > 30 days` filter, if the account has it. Otherwise the Skill ranks without ageing and says so. Age of the oldest open patch alert is the only date evidence.
- **The maintenance window is not in the data.** The Skill takes it from the user in plain words and never assumes it. Open question: whether site settings or policies can give it later.
- **Servers need the hostname typed.** By design. Open question from the scope: whether servers need an extra warning beyond the bold line.
- **The restart flag may lag.** After a restart the record can show the old flag until the device reports in again. The Skill states when the record was read and offers a second look.
- **A restart job can end with the device going offline.** Run Quick Job reports "job sent, device restarting" and this Skill checks the device later. It does not call that a failure.
- **Component names and variables differ per account.** The Skill uses the account's definitions. Without Reboot if Required, Shutdown-Reboot Device or the toast Component, it gives a plain-words suggestion only.
- **Windows first.** The three Components are [WIN]. Other devices are ranked and listed with a suggestion only.
- **Runs go through Run Quick Job.** This Skill writes run requests and never runs a job itself. The preview, the approval in chat, tool names per connector version and the job record are Run Quick Job's (see its known gaps). If the host cannot open another Skill, the user pastes the request into Run Quick Job.
- **One device per run request.** By design for now.
