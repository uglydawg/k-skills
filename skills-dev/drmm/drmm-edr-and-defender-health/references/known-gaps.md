# EDR and Defender Health — known gaps

Version 0.2.0

- **Health is read from status only.** `antivirus` has `product` and `status`. No tool returns definition date, tamper protection or last scan, and alerts carry `monitor_type` (for example `comp_script_ctx`) but no monitor name, so a Defender or AV monitor alert cannot be told apart from others. On the test tenant 100 open alerts showed no antivirus monitor type.
- **The `Antivirus Disabled` filter disagrees with device status.** On 9 Dec 2026 it returned 0 devices while 3 devices (all offline) reported `NotRunning`. The Skill reads status from the devices instead.
- **The `Datto EDR` filter is wider than its name.** On the test tenant its 89 devices reported Datto AV (79), Windows Defender (6), CrowdStrike (2) and no product (2). Membership is shown, not treated as proof of an EDR agent.
- **First cut is two products.** Microsoft Defender and Datto AV/EDR. Open question: which products come next.
- **Component effects are not in the Skill's notes.** The Skill states the Component's own description and labels it so. Names and variables differ per account; the test tenant had no Defender or Datto AV/EDR maintenance Component in its first 150.
- **Status comes from the audit** and can lag up to 24 hours after a fix.
- **`lastSeen` can lag on a device that is alive.** An online device with an old check-in is labelled, not hidden and not called offline.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Runs depend on `drmm-run-quick-job`.** If it is not installed, the run request is shown for the user to paste there; nothing runs from this Skill.
