# Weekly Client Health Report — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Scores each client's week across Datto RMM device health, Autotask service and IT Glue documentation, with the reasons for each score.

## What it never does

- Send reports to clients
- Run anything on a device or change anything

## How to ask

- `trifecta-weekly-client-health-report`
- `trifecta-weekly-client-health-report` with a scope or window named in plain words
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
