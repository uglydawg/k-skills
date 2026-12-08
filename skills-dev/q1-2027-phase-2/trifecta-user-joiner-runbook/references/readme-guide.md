# User Joiner Runbook — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Prepares the joiner checklist for one new user across the products: a device to assign, device preparation steps, records to create and the Microsoft 365 steps.

## What it never does

- Create accounts without approval
- Run anything itself: every run goes to `drmm-run-quick-job`, which waits for your yes
- Put more than one device in a run request
- Write or run its own scripts

## How to ask

- `trifecta-user-joiner-runbook`
- `trifecta-user-joiner-runbook` with a scope or window named in plain words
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
