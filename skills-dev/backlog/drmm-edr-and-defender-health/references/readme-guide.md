# EDR and Defender Health — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds devices where antivirus or EDR is present but not working, and for Microsoft Defender and Datto EDR proposes the maintenance step, one device at a time, only after your yes.

1. **Read.** Antivirus product and status, the EDR filter and alerts from the Defender and EDR monitors.
2. **Rank.** A script puts servers first, and not running before out of date.
3. **Fix.** You pick a device. The Skill previews the account's maintenance Component and waits for your yes.

## What it never does

- Disable or remove protection
- Call an empty antivirus record "no antivirus"
- Fix products outside the first cut: they are reported only
- Run anything without your yes to the exact preview
- Run on more than one device in a step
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
| `history_days` | 7 |
| `max_devices` | 100 |
| `timezone` | the user's |
| `html` | off |

## About the data

The device record shows product and status only. Tamper protection, definition age and scan state are seen only when the account runs the matching monitors; otherwise the report says it cannot see them.

## Approving a step

These steps change the protection on a device. The preview says so in bold. For a server you type the hostname.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
