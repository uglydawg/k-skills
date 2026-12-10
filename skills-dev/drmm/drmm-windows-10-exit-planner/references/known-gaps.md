# Windows 10 Exit Planner — known gaps

Version 0.2.0

- **Earlier readiness results cannot be read.** The account's readiness Component ("Windows 11 Readiness Check [WIN]" on the test tenant) writes to job output and optionally a UDF. The connector shows no UDFs on devices. Activity-log job rows carry a numeric `job.id`, not the job UID `get_job_status` needs (tried 9 Dec: 404), their summary is cut before the Component name, and no tool returns their output. So the Skill uses only results the user pastes.
- **No TPM, Secure Boot or processor generation.** `get_device_audit` has only the processor name and no OS section, although `_enhanced.sections_available` lists `operating_system`.
- **The processor hint is a name match.** It covers Intel Core and AMD Ryzen naming; Xeon, Celeron, Pentium, Athlon, ARM, Intel 7th generation and Ryzen 2000 stay "unknown". A virtual machine shows the host's processor.
- **ESU enrolment is not visible** to the connector.
- **Only memory, cores and storage minimums** are checked from the audit, and the system disk is taken to be C:.
- **Offline devices are last-known.** On the test tenant 28 of 30 Windows 10 devices were offline; the plan then rests on old audits.
- **Servers are out of scope.** Windows Server lifecycle is in `drmm-os-lifecycle`.
- **Audit size.** A VMware desktop audit is about 10 KB (some 60 empty memory slots), so `max_devices` defaults to 50.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
