# Password Hygiene Report — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reports password hygiene in IT Glue from metadata only: age since the last update, missing rotation, no linked resource; it never opens a password.

## What it never does

- Open, show, copy or rotate a password
- Run anything on a device or change anything

## How to ask

- `itglue-password-hygiene-report`
- `itglue-password-hygiene-report` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all active organisations, or the ones the user names |
| `rotate_days` | 365 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
