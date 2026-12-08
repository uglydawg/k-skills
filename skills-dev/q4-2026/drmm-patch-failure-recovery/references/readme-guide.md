# Patch Failure Recovery — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds why patches fail on one device and fixes the cause one step at a time, only after your yes.

1. **Read.** Failing and pending patches, patch alerts with their result codes, free space on the system volume, restart state.
2. **Map.** A script maps them to one cause and puts the steps in order: restart, free disk space, scan and repair Windows system files, reset Windows Update.
3. **Fix.** You say "run 1". The Skill hands the step to Run Quick Job, which previews it and waits for your yes. Each step is its own preview.
4. **Check.** The result shows after the next patch cycle. Reply "check" then.

Start from a site and it first lists the devices with patch install errors, servers first. You pick one.

## What it never does

- Run anything without your yes to the exact preview
- Run on more than one device in a step, or queue a chain of steps
- Write commands, scripts or registry paths
- Explain result codes it does not know: it shows them as they are
- Say "fixed" before a patch cycle has run

## How to ask

- `drmm-patch-failure-recovery "NWL-SRV02"` — one device
- `drmm-patch-failure-recovery "Northwind Legal"` — list the failing devices at a site
- `drmm-patch-failure-recovery "NWL-WS07" "why does KB5034441 fail"`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `history_days` | 14 |
| `disk_warn` | 10% |
| `timezone` | yours, else UTC |
| `html` | off |

## Codes it explains

`0x80070070` not enough disk space · `0x80073712` component store corrupt · `0x800f081f` source files missing · `0x80070643` generic installer failure. Any other code is shown as it is.

## Approving a step

Each step opens in Run Quick Job (`drmm-run-quick-job`), which shows what runs, on which device, with which settings, what it changes and who it disturbs. Windows Check is heavy and can run up to an hour. A restart loses unsaved work, so the preview says so in bold. For a server you type the hostname.

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
