# Agent Coverage and Health — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds agents that are behind the newest version in use, report no version, or have been offline a long time, and runs the direct health check on one device at a time, only after your yes.

1. **Read.** Agent version, online state and last seen.
2. **Rank.** A script puts servers first and the furthest behind first.
3. **Check.** You pick a device. The Skill previews Agent Health Direct-Check and waits for your yes.

## What it never does

- Call the newest version in your scope the latest release
- Claim coverage against your network: that data is not in the public API
- Repair or deploy agents
- Run anything without your yes to the exact preview
- Run on more than one device in a step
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
| `max_devices` | 100 |
| `timezone` | the user's |
| `html` | off |

## About the data

The latest agent release is not in the data, so "newest" means the highest version found in your scope. Versions come from the audit and can be up to 24 hours old. Coverage against your network (devices with no agent at all) needs Active Directory or network discovery lists that the public API does not offer.

## Approving a step

The direct check writes a summary to a UDF you name and contacts the RMM update servers. The preview says so.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
