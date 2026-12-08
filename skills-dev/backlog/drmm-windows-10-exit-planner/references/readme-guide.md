# Windows 10 Exit Planner — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Lists the Windows 10 devices still in your scope, what blocks each from Windows 11 as far as the data shows, and the order to move them.

## What it never does

- Run a readiness check or an upgrade (not in this version)
- Call a device ready without a readiness result
- Say whether extended security updates are in place
- Run anything on a device or change anything

## How to ask

- `drmm-windows-10-exit-planner "Northwind Legal"`
- `drmm-windows-10-exit-planner "the whole account"`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `max_devices` | 150 |
| `readiness_results` | none |
| `timezone` | the user's |
| `html` | off |

## About the data

The device record has no TPM, Secure Boot or processor-support information, and no extended-update enrolment. The report says so and treats those devices as "readiness not known". Hardware comes from the audit, up to 24 hours old.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
