# Job and Automation Run Review — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reads job results and the activity log, groups the failures by Component, site and error, and says whether a Component looks broken or the failures sit on offline devices.

## What it never does

- Retry a timed-out call in a loop
- Pretend the window is longer than what was read
- Run anything on a device or change anything

## How to ask

- `drmm-job-and-automation-run-review "the whole account"`
- `drmm-job-and-automation-run-review "Northwind Legal" window 3 days`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `window` | 7 days |
| `bad_component_min_devices` | 3 |
| `bad_component_min_rate` | 0.5 |
| `repeat_min` | 2 |
| `timezone` | the user's |
| `html` | off |

## About the data

The activity log is account-wide, has no device or time filter and can time out, so the report always says how much of your window it actually read.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
