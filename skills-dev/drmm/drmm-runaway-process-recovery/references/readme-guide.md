# Runaway Process Recovery — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds Datto RMM devices with a runaway process (sustained CPU or memory alerts, process monitors) and prepares a fix per device.

## What it never does

- Stop security, backup or RMM agent processes
- Restart a server without the typed hostname
- Run anything itself: every run goes to `drmm-run-quick-job`, which waits for your yes
- Put more than one device in a run request
- Write or run its own scripts

## How to ask

- `drmm-runaway-process-recovery`
- `drmm-runaway-process-recovery` with a scope or window named in plain words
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
