# Run Component — connector notes

Read when a field you need is missing, a value looks wrong, or a call fails.

## Status of these notes

Drafted on 23 Nov 2026 **without access to a live tenant**. What is confirmed and what is not:

| Item | Source | Status |
|---|---|---|
| Tool names `list_components`, `create_job`, `get_job_status` | Kaseya `mcp-servers` README tool table | Confirmed by documentation |
| `create_job` runs one component on one device, returns a job UID, previews by default and needs explicit confirmation to submit | README tool table | Confirmed by documentation |
| `get_job_status` returns status, per-device results, stdout and stderr | README tool table | Confirmed by documentation |
| `get_job_status` works only for jobs created by `create_job` | Kaseya `drmm-device-timeline` known gaps | Confirmed by Kaseya notes |
| `list_components` page size 50 is about 23 KB | Kaseya connector notes, measured 30 Sep 2026 | Confirmed by Kaseya notes |
| Argument names for all three tools (device, component, variables, confirmation flag) | — | **Not verified.** The skill reads them from the live schema |
| Component fields: UID, name, description, category, variables (name, type, default, direction, description) | Datto RMM API v2 component resource | **Assumed** — verify against the connector |
| Job and per-device state values | — | **Not verified.** Report the raw value when it does not map clearly to succeeded, failed, running or queued |
| What happens to a job sent to an offline device (how long it waits) | — | **Not verified** |

Replace each "Not verified" row with the measured value after the first run on a sandbox
tenant, and record the date.

## Page sizes

| Call | Max per page | Size at that max |
|---|---|---|
| `list_devices` | 100 | ~45 KB |
| `list_sites` | 100 | ~35 KB |
| `list_components` | 50 | ~23 KB |

Sizes from Kaseya's connector notes (30 Sep 2026). A tool result over about 50 KB fails in
Claude Desktop.

## Behaviour the skill depends on

- **Preview, then confirm.** The skill calls `create_job` once without the confirmation
  argument (preview), and once with it after the user confirms in chat. If the live schema
  differs (for example, the preview is a separate flag that defaults to off), follow the
  schema so that the first call cannot submit. If that cannot be guaranteed, stop.
- **One submit per device.** A repeated submit runs the component again. There is no
  idempotency key in the documented tool set.
- **Who did it.** Jobs are recorded in Datto RMM under the API user whose key the connector
  uses, not under the technician who confirmed. The report says so and lists the job UIDs.
- **Approval prompts.** The MCP server cannot tell whether a person approved a call. Keep
  `create_job` on "Needs approval" in the client. The chat confirmation in this skill is in
  addition to that prompt, not a replacement for it.
