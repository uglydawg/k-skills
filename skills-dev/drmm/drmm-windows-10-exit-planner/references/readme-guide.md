# Windows 10 Exit Planner — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Lists the Windows 10 devices still in your scope, what blocks each from Windows 11 as far as the data shows, a cautious processor hint, and the order to move them.

## What it never does

- Run a readiness check or an upgrade
- Call a device ready without a readiness result
- Call a processor supported or unsupported as fact: it gives a hint from the name
- Say whether extended security updates are in place
- Run anything on a device or change anything

## How to ask

- `drmm-windows-10-exit-planner "Northwind Legal"`
- `drmm-windows-10-exit-planner "the whole account"`
- `drmm-windows-10-exit-planner "the whole account"` and paste readiness results you already have
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `max_devices` | 50 |
| `readiness_results` | none |
| `timezone` | the user's |
| `html` | off |

## About the data

The device record and the hardware audit have no TPM, Secure Boot, processor-support or extended-update information, and no operating-system section. The processor name gives a cautious hint only. The connector cannot read an earlier Windows 11 readiness result: paste it if you have it. Without one, a device is "readiness not known". Hardware comes from the audit, up to 24 hours old.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
