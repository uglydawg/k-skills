# Agent Coverage and Health — known gaps

Version 0.1.0

- **No latest-release source.** Open question from the scope: where the latest agent version comes from. For 0.1.0 the Skill uses the newest version seen in the scope and says so.
- **No coverage against the network.** Network discovery and Active Directory lists are not in the public API, so devices with no agent are invisible. The Skill covers agent health only and says so on every report.
- **Agent Health Direct-Check writes a UDF**, and the Skill must ask for a free one. Open question: a variant that writes nothing.
- **The Skill does not repair or deploy agents.** Deployment by Group Policy or Intune is a plain-words suggestion.
- **Long-offline devices belong to the stale-device Skill.** Their count is shown and handed over.
- **Agent version string format.** The script compares dotted numbers. A product-specific format would need a small change.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Components differ per account.** The Skill uses the account's names and variables; a missing Component means a plain-words suggestion.
- **Old Components can succeed without a result.** Stderr is read; "ran, no result" is reported.
- **Tool names differ by connector version.** v0.4.0 has `create_job` with a preview mode. Some servers expose `create_quick_job` without one: the Skill then builds the preview itself and still waits for the yes.
- **Approval goes through the chat** and the activity log shows the job, not the person who approved. See the Quick Job path.
- **One device per run.** By design for now.
- **Software and hardware data come from the audit**, which can take up to 24 hours to refresh. A manual Run audit on the device in the Datto RMM console refreshes it at once; the public API cannot start one and that will not change.
