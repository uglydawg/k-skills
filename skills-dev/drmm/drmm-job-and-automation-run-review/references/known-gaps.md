# Job and Automation Run Review — known gaps

Version 0.2.0

- **No job list and no outcome in the activity log.** There is no list-jobs endpoint. Job rows show device, time and `job.deployment_id`; `job.id` is numeric, usually cut off, and is not the uid `get_job_status` needs. Outcomes are known only for uids the user or Run Quick Job supplies.
- **Summary cut at about 200 characters.** Only fields before the cut are read. Component names, policy names and patch details are usually lost.
- **`has_output` cannot be read.** No tool returns the output it points to. It is reported as a count, not as a result.
- **No site scope.** `list_activity_logs` takes a device, a filter of 100 devices or fewer, or the account. A site is read through a matching filter or account-wide with rows kept by site name.
- **Account-wide reads are short.** One page of 50 rows covered about 12 hours on the test tenant; a week needs many pages. The page cap and the hours read are printed every time.
- **"Offline now", not "offline then".** The connector cannot say whether a device was offline when its job ran. `lastSeen` can be days old on a device that is online and running jobs; that is labelled check-in stale.
- **Thresholds are proposed defaults.** Three online devices and a 50% failure rate for "looks like the Component", two failures for a repeat. They need the owner's review.
- **Overlaps Device Job History Review (Q1A-DR-5).** That Q1 2027 Skill reviews one device's jobs from the same activity log and job status. This Skill covers many devices. No action needed now.
- **Overlaps Alert Noise Review** for repeat patterns; this Skill looks at jobs, that one at alerts.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
