# Windows 10 Exit Planner — known gaps

Version 0.1.0

- **Readiness is mostly unknown.** The readiness result lives in a UDF or job output, not the device record. Version 0.2.0 will run the readiness Component per device through the Quick Job path.
- **ESU enrolment is not visible** to the connector.
- **Only memory, cores and storage minimums** are checked from the audit.
- **Open questions:** whether the account has a Windows 10 filter, and which readiness source to trust when the audit and the Component disagree.
- **Servers are out of scope.** Windows Server lifecycle is in `drmm-os-lifecycle`.
- **Version 0.2.0** adds the gated upgrade run; the Skill's execution field changes with it.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
