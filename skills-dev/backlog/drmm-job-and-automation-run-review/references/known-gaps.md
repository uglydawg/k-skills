# Job and Automation Run Review — known gaps

Version 0.1.0

- **Activity log limits.** Account-wide, no device or time filter, pages, may time out, may return few entries. The window and coverage are printed every time.
- **"Offline now", not "offline then".** The connector cannot say whether a device was offline when its job ran.
- **Thresholds are proposed defaults.** Three online devices and a 50% failure rate for "looks like the Component", two failures for a repeat. They are new judgement, not taken from an existing Skill, and need the owner's review.
- **Job result detail varies by Component.** Error text may be empty or cut off.
- **Overlaps Alert Noise Review** for repeat patterns; this Skill looks at jobs, that one at alerts.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
