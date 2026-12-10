# Undocumented Device Finder — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds Datto RMM devices with no matching IT Glue configuration, or whose configuration is out of date, per client.

## What it never does

- Create or edit configurations
- Run anything on a device or change anything

## How to ask

- `trifecta-undocumented-device-finder`
- `trifecta-undocumented-device-finder` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `stale_days` | 365 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
