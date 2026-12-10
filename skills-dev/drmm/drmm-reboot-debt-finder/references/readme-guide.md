# Reboot Debt Finder — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds the devices that still need a restart to finish patching, ranks them, and restarts them one device at a time, only after your yes.

1. **Read.** Devices with a restart pending in your scope, with their patch status and whether they have gone 30+ days without a restart.
2. **Rank.** A script orders them: servers behind on patching or long-running first, then other servers, then workstations. Offline devices are listed apart as "last reported".
3. **Restart.** You pick one row. For a workstation with someone logged on the Skill offers a notification with a Restart button first. Otherwise it hands Reboot if Required to Run Quick Job. Each is its own step with its own yes there. For a server you type the hostname.

## What it never does

- Restart anything without your yes to the exact preview
- Restart more than one device in a step
- Guess when the restart is due or when your maintenance window is
- Write or run its own scripts
- Retry a restart on its own

## How to ask

- `drmm-reboot-debt-finder "Northwind Legal"` — a site
- `drmm-reboot-debt-finder "all servers waiting on a restart"` — the account
- `drmm-reboot-debt-finder "NWL-SRV02"` — one device
- Add your window in plain words: `window Sundays 22:00 to 04:00, now is inside it`. Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `window` | not set |
| `include_workstations` | on |
| `timezone` | yours, else UTC |
| `html` | off |

## About the data

The connector shows that a restart is pending. It does not show since when, or the last restart time. "No restart in 30+ days" comes from the account's `Reboot > 30 days` filter. How long a restart has been waiting is judged only from the age of the oldest open patch alert, and the report says so.

## Approving a step

Each step opens in Run Quick Job (`drmm-run-quick-job`), which shows a preview: what runs, on which device, what it changes and who it disturbs. A restart loses unsaved work, so the preview says so in bold and names the logged-on user. Reply yes or press Run, only when the preview names the right step and device. For a server you type the hostname.

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
