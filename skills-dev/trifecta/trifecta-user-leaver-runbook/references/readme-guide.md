# User Leaver Runbook — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Runs the leaver checklist for one user across Datto RMM, Autotask and IT Glue, and Microsoft 365 when connected: what the user has, what to remove, and the device steps.

## What it never does

- Disable accounts or wipe devices without approval
- Show passwords
- Run anything itself: every run goes to `drmm-run-quick-job`, which waits for your yes
- Put more than one device in a run request
- Write or run its own scripts

## How to ask

- `trifecta-user-leaver-runbook`
- `trifecta-user-leaver-runbook` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
