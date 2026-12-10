# Agent Coverage and Health — known gaps

Version 0.2.0

- **No latest-release source.** The Skill uses the newest version seen in the scope and says so.
- **Agent version costs one call per device.** It is read from `list_device_software`, not the device record, so large scopes are capped by `max_software_reads` and the rest show "version not read".
- **A missing `Datto RMM` row means not known.** Seen on 9 Dec on an online Windows 11 device with 33 other rows. Cause not known.
- **Version string format is not verified.** Live versions jump from 4.4.x to 15.2.x. The script compares dotted numbers, which orders these correctly, but the meaning of the jump is not confirmed.
- **`lastSeen` lags on online devices.** On 9 Dec several online servers showed a `lastSeen` 2 to 6 days old. The Skill labels them check-in stale and does not call them offline.
- **No coverage against the network.** Network discovery and Active Directory lists are not in the public API, so devices with no agent are invisible. The Skill covers agent health only and says so on every report.
- **Agent Health Direct-Check is Windows only.** macOS and Linux devices get findings but no check.
- **The Skill does not repair or deploy agents.** Deployment by Group Policy or Intune is a plain-words suggestion.
- **Long-offline devices belong to the stale-device Skill.** Their count is shown and handed over.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Runs depend on `drmm-run-quick-job`.** If it is not installed, the run request is shown for the user to paste there; nothing runs from this Skill.
