# Draft B: note for the Kaseya Automation Content Team

**Status:** draft for Sean O'Dea to send himself. Not sent.

**To:** Kaseya Automation Content Team
**From:** Sean O'Dea
**Subject:** Q4 2026 Datto RMM Skills: read-only test findings (connector gaps and Skill bugs)

Hi team,

Here are my findings from the Q4 2026 read-only test on 1 Dec 2026. I kept the facts from the test apart from my suggestions.

## What was and wasn't tested

I tested the eight Datto RMM Q4 Skills live on my Datto RMM test tenant (21 sites, 179 devices), four cases each: readme, a normal run, an empty scope, and a failure case. All 32 live sessions finished. A check of all 32 transcripts found no write-tool calls (`create_job`, `resolve_alert`, `update_device_udfs`) and no calls to a tool the connector doesn't list.

The failure case was simulated with a 3-call budget, or with a missing or offline device. It was not a real connector timeout.

**I did not test these six Skills live:**

- autotask-repeat-contact-and-duplicate-ticket-finder
- autotask-stale-and-waiting-ticket-sweep
- autotask-ticket-triage-and-routing
- itglue-configuration-hygiene
- itglue-documentation-coverage-league
- trifecta-close-out-sweep

No Autotask or IT Glue connector was set up, and trifecta needs both Datto RMM and Autotask. For these six I ran each bundled script on invented sample rows and on an empty list. All six exited cleanly. That proves the scripts only. It says nothing about how the Skills behave against a real tenant.

## Facts from the test: connector (drmm v0.4.0)

- **`list_devices` scoping.** It needs exactly one of `site_uid`, `filter_id`, hostname, device ID or MAC. An unscoped call returns 400, and so does `filter_id` combined with `site_uid`. Several runs wasted a call on this, including under the 3-call budget.
- **`device_type`.** It comes back as "Main System Chassis", not "server". The patch-failure run mapped devices to servers by OS name instead.
- **No account timezone.**
- **Webhook and diagnostic gaps.** Webhook delivery shows `WEBHOOK_EXECUTION_ERROR` on nearly every alert. Component and backup diagnostics are truncated. Event-log alerts carry no event text. The activity and job audit has no actor.
- **`create_job` preview counts as a write.** Run Quick Job's preview step calls `create_job` without `confirm`. My test setup blocked that as a write-tool call, so I built the preview from component metadata only. I did not call it, so I can't say what the connector returns.

I saw no rate-limit errors from the connector in any tool result, in this test or the 30 Nov test.

## Facts from the test: client output limit (not the connector)

- **Large results are spilled to a file.** A page of 100 alerts is about 57,000 characters. The connector returned it in full, but Claude Code rejected it as too large for context ("exceeds maximum allowed tokens") and saved it to a file. Morning Pulse, Alert Noise Review, Disk Space and Reboot Debt all hit this, and finished by parsing the saved file with local scripts. Other Claude clients may have a similar limit. I haven't checked.

## Facts from the test: Skills

- **Disk Space** (v0.1.0). `SKILL.md` refers to `references/quick-job-path.md`, which is not in that Skill's folder. The file exists under Patch Failure, Reboot Debt and Run Quick Job. Disk Space also names `list_default_filters` and `list_custom_filters`. The connector has `list_device_filters` and neither of those two.
- **Trifecta close-out sweep** (v0.1.0). The text names `list_open_alerts` and `list_device_resolved_alerts`. The connector has `list_alerts`. I checked this by comparing tool names only. I did not run the Skill live.
- **Device Troubleshooter** (v0.3.0). The Skill passed. I found three playbook mismatches with my account:
  - The Windows Check variables have a different shape from the one the playbook expects.
  - "List Software Installation Actions" has category `applications`, so the Skill's scripts-only rule blocks it.
  - "Export Scheduled Tasks List" is not in the account's component catalogue (354 components).
- **Stale & Ghost Devices** (v0.2.0). The normal run's report was timestamped 10:30 EST, but the session ended at 10:22. I haven't checked where the report gets its clock.
- **Empty-scope green verdict.** Four Skills showed a 🟢 headline on a site with 0 devices. Each report did say the site had 0 devices. That is covered in a separate proposal.
- **`list_devices` at account scope.** Patch Failure and Disk Space have no valid account-wide device read. Both tables list only site or hostname reads, and Disk Space's fallback names filter tools the connector lacks. The patch-failure normal run's unscoped call failed, and it recovered by listing 20 sites. Alert Noise says to read `list_devices filter_id` for its dormant and server sets. On a site run, the model combined that with `site_uid` and got a 400.
- **Description length.** By my check, the `description` field is close to the 1,024-character cap in three Skills: Stale & Ghost Devices (1,015), Alert Noise Review (1,008) and Patch Failure Recovery (1,003). The rest are 969 characters or fewer. I haven't tested whether any client truncates these.

## Suggestions (mine, not test results)

- Have the Skills fetch alerts in pages of 40–50 rather than 100, so a page fits in the client's context. Server-side alert filtering on the connector would also help.
- Consider letting the connector's `list_devices` accept what Datto's own API accepts. The public API spec (Datto RMM API 2.0.0, build 327) takes `filterId` on `/v2/site/{siteUid}/devices` and has `/v2/account/devices` with no selector required. The connector returns 400 for both.
- Give every Skill a valid account-wide device read (the `All Devices` filter, as Morning Pulse does), and document that `filter_id` and `site_uid` can't be combined. For a site run, read the filter set account-wide and intersect it with the site's devices locally.
- Ask the connector team whether a read-only preview of `create_job` can exist, so Run Quick Job doesn't depend on a write-tool call to show it.
- Decide whether the Skills should use device type, OS name or another field to find servers, since `device_type` isn't reliable.
- Add the missing `quick-job-path.md` to Disk Space, or remove the reference. Correct the tool names in Disk Space and trifecta to match the connector.
- Update the Device Troubleshooter playbook for the three mismatches above, or tell the Skill how to handle a missing component.
- Keep any new text in the body of each SKILL.md, not the `description`, for the three Skills near the cap.

I can re-test any fixed Skill on my test tenant. Autotask and IT Glue connectors still need to be set up before I can test those Skills live.

Sean