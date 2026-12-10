# Disk Space Rescue and Forecast — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds the disks that are full or filling, shows what is eating them and, only after your yes, frees space on one device at a time.

1. **Read.** Disk free space for every fixed volume in your scope, plus when disk alerts fired.
2. **Rank.** A script ranks the volumes. Servers come first. Offline devices are listed apart as "last reported".
3. **Rescue.** You pick one row. The Skill hands Get Largest Files and Folders, then Disk Cleanup, to Run Quick Job, each as its own step with its own yes. It checks the free space afterwards.

## What it never does

- Run anything without your yes to the exact preview
- Run on more than one device in a step
- Write or run its own scripts
- Delete the RMM agent's logs or the page file, or empty the Recycle Bin unless you ask
- Resolve alerts

## How to ask

- `drmm-disk-space-rescue-and-forecast "Northwind Legal"` — a site
- `drmm-disk-space-rescue-and-forecast "all servers under 10% free"` — the account
- `drmm-disk-space-rescue-and-forecast "NWL-SRV02" "what is filling C:"` — one device
- Add `html` for a styled page. Add `disk_warn 15` or `look back 14 days` in plain words.

## Parameters

| Parameter | Default |
|---|---|
| `disk_warn` | 10% |
| `disk_critical` | 5% |
| `disk_full_days` | 14 |
| `history_days` | 7 |
| `max_devices` | 40 |
| `timezone` | yours, else UTC |
| `html` | off |

## About the forecast

Days to full needs two readings of free space, or a predicted date from the account's predicted-disk-full monitor. Without one of them the report goes ahead anyway, says "one data point, so no forecast" and ranks on free space and alert history. Nothing is stored between runs.

## About checking the result

The audit can take up to 24 hours to show the freed space. Run audit on the device in the Datto RMM console refreshes it at once; the public API cannot start one. For an immediate check the Skill offers to re-run Get Largest Files and Folders, which reads the disk live.

## Approving a step

Each step opens in Run Quick Job (`drmm-run-quick-job`), which shows a preview: what runs, on which device, with which settings, what it changes and who it disturbs. Reply yes or press the Run button, only when the preview names the right step and device. For a server step that disturbs users you type the hostname.

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
