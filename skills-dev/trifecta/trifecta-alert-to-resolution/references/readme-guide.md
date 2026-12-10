# Alert-to-Resolution — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Takes one Datto RMM alert to resolution: diagnoses the device, hands the fix to Run Quick Job, records the outcome on the linked Autotask ticket and links the IT Glue configuration.

## What it never does

- Close a ticket (requested tool)
- Create a ticket
- Run anything itself: every run goes to `drmm-run-quick-job`, which waits for your yes
- Put more than one device in a run request
- Write or run its own scripts

## How to ask

- `trifecta-alert-to-resolution`
- `trifecta-alert-to-resolution` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `window` | 7 days |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
