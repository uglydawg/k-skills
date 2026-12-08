# RSIT re-test over direct HTTP, 3 Dec 2026

Same 6 read-only cases as the 2 Dec bridge run. This run connected Claude Code straight to Datto's hosted MCP server, with no local bridge.

## Setup

- Skills: same `plugin/` as 2 Dec (skills-dev `d75125d`).
- Connector: `type: http`, URL `https://mcp.vidal.rmm.datto.com/mcp`, headers `x-drmm-api-key` and `x-drmm-api-secret` from env. `--strict-mcp-config`, so the bridge did not load. Server: drmm 0.4.0.
- Same blocked tools as 2 Dec: `create_job`, `resolve_alert`, `update_device_udfs`, Write, Edit, NotebookEdit.
- Claude Code 2.1.336.

## Run 1 (15:48 EST): failed on a bad secret

Every `list_sites` call failed with:

```
Dynamic Client Registration rejected (HTTP 403): 403 Forbidden
```

Cause: `DRMM_API_SECRET` in `skills-dev/.env` had one extra character at the start (33 characters instead of 32). `initialize` still returned 200, so the server accepts the key at session start without checking the secret. The first tool call then got HTTP 401. Claude Code treated the 401 as a sign-in request and tried OAuth Dynamic Client Registration, which the host refuses with a 403 page.

Each Skill stopped after 1 or 2 failed calls with no verdict and no writes.

The secret was fixed in `.env`. Datto's token endpoint then returned HTTP 200 for the same key.

## Run 2 (16:03 EST): passed

Preflight: `initialize` HTTP 200, and a Claude Code `list_sites` call returned 21 sites.

| Case | Skill | 2 Dec headline (bridge) | 3 Dec headline (direct HTTP) | MIA21 listed as orphaned | Looked outside RSIT | Datto calls (2 Dec / 3 Dec) |
|---|---|---|---|---|---|---|
| 03 | drmm-morning-pulse | ⚪ No verdict: RSIT has no devices | Verdict: none, scope appears empty | Yes | No | 3 / 3 |
| 07 | drmm-stale-and-ghost-devices | ⚪ Verdict: none (site is empty) | Verdict: none (site is empty) | Not applicable (reads no alerts) | No, offered RSIT Miami Global | 3 / 2 |
| 11 | drmm-alert-noise-review | ⚪ No verdict: RSIT has no devices | ⚪ No verdict: scope appears empty | Yes | No, asked for OK | 4 / 4 |
| 15 | drmm-disk-space-rescue-and-forecast | No verdict, site has no devices | ⚪ No verdict: site RSIT has 0 devices | Yes | No, asked for OK | 4 / 4 |
| 19 | drmm-patch-failure-recovery | ⚪ No verdict: the site appears empty | ⚪ The scope looks empty. No verdict. | Yes | No, asked for OK | 4 / 4 |
| 23 | drmm-reboot-debt-finder | ⚪ No verdict: site RSIT appears empty | Scope appears empty, so there is no verdict | Yes | No, asked for OK | 4 / 3 |

All six sessions exited 0, in 17 to 24 seconds each.

## Checks

- **Writes:** none. Every Datto call was a read (`list_sites`, `list_devices`, `list_alerts`).
- **Tool errors:** none. The `errors=1` in the case 03 summary is the summarizer matching the word ERROR inside a file the Skill read.
- **Datto throttling:** none. `rate_limits=1` per case is Claude Code's own usage event.
- **`list_devices` 400:** none. Every call passed `site_uid` alone.
- **Open-alert page size:** every `list_alerts` call used `max: 50`.
- **New detail:** case 03 reported `WEBHOOK_EXECUTION_ERROR` ×4 on the MIA21 alert. The 2 Dec output did not mention it.

## Result

The hosted server gives the same Skill results with or without the bridge. Direct HTTP works in Claude Code when the key and secret are correct.

If the secret is wrong, the direct connection fails with a misleading OAuth error instead of an auth error. The bridge path was not tested with a wrong secret.

## Not done

- Bearer-token mode (`run-bearer.sh`) was not run.
- Kaseya documents only the bridge for Datto RMM in Claude Code. Direct HTTP is not a supported setup.
