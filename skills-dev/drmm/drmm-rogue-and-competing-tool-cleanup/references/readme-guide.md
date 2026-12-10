# Rogue and Competing Tool Cleanup — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds devices that run another RMM or a remote-access tool, tells leftovers you named from tools nobody expected, and hands the removal of one tool from one device to Run Quick Job, which waits for your yes.

1. **Read.** Software lists for your scope, matched against a catalogue of 108 RMM, remote-access and tunnel products.
2. **Label.** Only tools you name as "expected gone" are called leftovers. Everything else is "unexpected" and is yours to judge.
3. **Remove.** You pick a device and a tool. The Skill writes a run request with the account's uninstaller Component and hands it to Run Quick Job, which previews it and waits for your yes; you type the tool's name.

## What it never does

- Flag Datto or other Kaseya products (Datto RMM, Datto AV and EDR, Datto backup, RocketCyber, VSA, VSA X, Pulseway, Unitrends)
- Use an installer Component as an uninstaller
- Decide that a tool is a leftover without you saying so
- Write an uninstall command or script
- Run anything itself: every run goes to `drmm-run-quick-job`, which waits for your yes
- Put more than one device in a run request
- Write or run its own scripts

## How to ask

- `drmm-rogue-and-competing-tool-cleanup "Northwind Legal" expected_gone "ConnectWise Automate"`
- `drmm-rogue-and-competing-tool-cleanup "all customers" extra_watch "RustDesk"`
- `drmm-rogue-and-competing-tool-cleanup "NWL-WS07"`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `expected_gone` | none |
| `extra_watch` | none |
| `max_devices` | 60 |
| `timezone` | the user's |
| `html` | off |

## About the data

Software lists come from the audit and can be up to 24 hours old. Each row is a name and a version only. A match says the software is installed, not that it is running. Last check-in can lag days behind on a device that is online; the Skill labels that "check-in stale" and does not call the device offline.

## Removals

Removing a remote tool can end technicians' access through it. The run request says so in bold and asks Run Quick Job to have you type the tool's name, and the hostname for a server.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
