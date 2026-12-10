# Agent Coverage and Health — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds agents that are behind the newest version in use, have no version in the software list, are online but not checking in, or have been offline a long time, and hands the direct health check on one device at a time to Run Quick Job, which waits for your yes.

1. **Read.** Online state, last check-in, and the agent version from each device's software list.
2. **Rank.** A script puts servers first and the furthest behind first.
3. **Check.** You pick a device. The Skill writes a run request for Agent Health Direct-Check and hands it to Run Quick Job.

## What it never does

- Call the newest version in your scope the latest release
- Call a device offline because its last check-in is old
- Claim coverage against your network: that data is not in the public API
- Repair or deploy agents
- Run anything itself: every run goes to `drmm-run-quick-job`, which waits for your yes
- Put more than one device in a run request
- Write or run its own scripts

## How to ask

- `drmm-agent-coverage-and-health "Northwind Legal"`
- `drmm-agent-coverage-and-health "the whole account"`
- `drmm-agent-coverage-and-health "NWL-WS07"`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `offline_days` | 30 |
| `stale_hours` | 24 |
| `max_software_reads` | 25 |
| `max_devices` | 100 |
| `timezone` | the user's |
| `html` | off |

## About the data

Device records carry no agent version. The Skill reads it from the `Datto RMM` row of each device's software list, one call per device, up to `max_software_reads`. The latest agent release is not in the data, so "newest" means the highest version found in your scope. Last check-in can lag days behind on a device that is online; the Skill labels that "check-in stale" and does not call the device offline. Coverage against your network (devices with no agent at all) needs Active Directory or network discovery lists that the public API does not offer.

## Approving a step

The direct check reads agent services and connectivity and contacts the RMM servers. It writes a UDF only if you name one. Run Quick Job shows the preview and waits for your yes.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
