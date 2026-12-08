# EDR and Defender Health — known gaps

Version 0.1.0

- **Health is read from status and monitor alerts.** The device record has no definition date, tamper flag or scan time. Open question from the scope: how an unhealthy state is read for each product without running something. Answer for 0.1.0: status plus monitor alerts, and "cannot see" when no monitor exists.
- **First cut is two products.** Microsoft Defender and Datto EDR. Open question: which products come next.
- **Component effects are not in the Skill's notes.** The Skill states the Component's own description and labels it so. Names and variables differ per account.
- **EDR presence needs the account's EDR filter.** Without one the Skill cannot tell which devices carry an EDR agent.
- **Empty antivirus records are common** and can change between runs; they are counted as no data.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Components differ per account.** The Skill uses the account's names and variables; a missing Component means a plain-words suggestion.
- **Old Components can succeed without a result.** Stderr is read; "ran, no result" is reported.
- **Tool names differ by connector version.** v0.4.0 has `create_job` with a preview mode. Some servers expose `create_quick_job` without one: the Skill then builds the preview itself and still waits for the yes.
- **Approval goes through the chat** and the activity log shows the job, not the person who approved. See the Quick Job path.
- **One device per run.** By design for now.
- **Software and hardware data come from the audit**, which can take up to 24 hours to refresh. A manual Run audit on the device in the Datto RMM console refreshes it at once; the public API cannot start one and that will not change.
