# EDR and Defender Health — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds devices where antivirus or EDR is present but not working, and for Microsoft Defender and the Datto AV/EDR product hands the maintenance step to Run Quick Job, one device at a time. Nothing runs without your yes there.

1. **Read.** Antivirus product and status on each device, and the Datto EDR filter.
2. **Rank.** A script puts servers first, and not running before out of date.
3. **Fix.** You pick a device. The Skill writes a run request for Run Quick Job, which previews the account's maintenance Component and waits for your yes.

## What it never does

- Disable or remove protection
- Call an empty antivirus record "no antivirus"
- Fix products outside the first cut: they are reported only
- Claim anything about tamper protection, definitions or scans
- Run anything itself: every run goes to `drmm-run-quick-job`, which waits for your yes
- Put more than one device in a run request
- Write or run its own scripts

## How to ask

- `drmm-edr-and-defender-health "Northwind Legal"`
- `drmm-edr-and-defender-health "all servers"`
- `drmm-edr-and-defender-health "NWL-SRV02"`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `max_devices` | 100 |
| `stale_hours` | 24 |
| `timezone` | the user's |
| `html` | off |

## About the data

The device record shows antivirus product and status only. Tamper protection, definition age and scan times are not visible through the connector, and the report says so instead of guessing. ESXi hosts have no antivirus record and are left out by name.

## Approving a step

These steps change the protection on a device. Run Quick Job shows the preview, says so in bold, and for a server asks you to type the hostname.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
