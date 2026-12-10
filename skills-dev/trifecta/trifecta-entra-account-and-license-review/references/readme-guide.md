# Entra Account and License Review — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reviews one client's Entra ID accounts and Microsoft 365 licences against the people in Autotask and IT Glue and the users seen on Datto RMM devices.

## What it never does

- Disable accounts or remove licences
- Run anything on a device or change anything

## How to ask

- `trifecta-entra-account-and-license-review`
- `trifecta-entra-account-and-license-review` with a scope or window named in plain words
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
