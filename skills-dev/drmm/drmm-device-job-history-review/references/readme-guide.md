# Device Job History Review — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reviews the jobs and Components run on one Datto RMM device: what ran, when, who started it, and which failed or returned nothing.

## What it never does

- Rerun a job
- Show script content
- Run anything on a device or change anything

## How to ask

- `drmm-device-job-history-review`
- `drmm-device-job-history-review` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the whole account, or the sites the user names |
| `window` | 7 days |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
