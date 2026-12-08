# Alert Storm Triage — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds alert storms: devices and sites with a burst of alerts in a short window, grouped by monitor, with the driver named.

## What it never does

- Resolve or mute alerts
- Change monitors
- Run anything on a device or change anything

## How to ask

- `drmm-alert-storm-triage`
- `drmm-alert-storm-triage` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the whole account, or the sites the user names |
| `window` | 7 days |
| `storm_count` | 20 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
