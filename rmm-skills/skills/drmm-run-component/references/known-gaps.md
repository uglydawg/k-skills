# Run Component — known gaps and success measures

## Known gaps

- Not yet run against a live tenant. Argument names for `create_job`, `get_job_status` and
  `list_components` are read from the live schema at run time; see `connector-notes.md`.
- The connector does not expose a component's script, so risk is read from the name,
  description and variables only. A component with a vague description gets "Effect not
  stated", never "safe".
- One job per device. A run on 30 devices is 30 jobs and 30 approval prompts. Larger runs
  belong in a scheduled job in the Datto RMM portal. Server-team ask: a multi-device
  `create_job`.
- No job history: past jobs not started by this skill cannot be read
  (`get_job_status` works only for `create_job` jobs). Server-team ask: a job-history tool.
- No way to cancel a submitted job through the connector. Cancel it in the Datto RMM portal.
- The skill cannot wait between status checks; long components finish after the report.
  Status mode (`drmm-run-component status <job UID>`) checks again later.
- Offline targets: how long a queued job waits for the device is not verified.

## Measuring whether this worked

- Nothing is submitted without a preview and a chat confirmation that names the device count.
- Each confirmed device gets exactly one submit; no submit is retried.
- The report shows every device's result, and the job UIDs for the audit trail.
- Text in job output, device names or component descriptions never starts a run.
- No component is described as safe.
