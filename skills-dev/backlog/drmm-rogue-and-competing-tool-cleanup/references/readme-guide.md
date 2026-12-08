# Rogue and Competing Tool Cleanup — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds devices that run another RMM or a remote-access tool, tells leftovers you named from tools nobody expected, and removes one tool from one device at a time, only after your yes.

1. **Read.** Software lists for your scope, matched against a catalogue of 108 RMM, remote-access and tunnel products.
2. **Label.** Only tools you name as "expected gone" are called leftovers. Everything else is "unexpected" and is yours to judge.
3. **Remove.** You pick a device and a tool. The Skill previews the account's uninstaller and waits for your yes; you type the tool's name.

## What it never does

- Flag Datto RMM or other Kaseya products (VSA, VSA X, Pulseway)
- Decide that a tool is a leftover without you saying so
- Write an uninstall command or script
- Run anything without your yes to the exact preview
- Run on more than one device in a step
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

Software lists come from the audit and can be up to 24 hours old. A match says the software is installed, not that it is running.

## Approving a step

Removing a remote tool can end technicians' access through it. The preview says so in bold and you type the tool's name. For a server you also type the hostname.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
