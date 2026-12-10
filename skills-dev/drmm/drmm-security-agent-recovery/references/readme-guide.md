# Security Agent Recovery — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds Datto RMM devices whose antivirus or EDR agent is not running, out of date or missing, and prepares a repair per device.

## What it never does

- Disable, remove or replace a security product
- Run anything itself: every run goes to `drmm-run-quick-job`, which waits for your yes
- Put more than one device in a run request
- Write or run its own scripts

## How to ask

- `drmm-security-agent-recovery`
- `drmm-security-agent-recovery` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the whole account, or the sites the user names |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
