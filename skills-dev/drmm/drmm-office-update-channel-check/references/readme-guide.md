# Office Update Channel Check — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Checks the Microsoft 365 Apps update channel and build on Datto RMM devices against the MSP's chosen channel and a minimum build.

## What it never does

- Change the channel
- Install or remove Office
- Run anything on a device or change anything

## How to ask

- `drmm-office-update-channel-check`
- `drmm-office-update-channel-check` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the whole account, or the sites the user names |
| `min_build` | 16.0.17928 |
| `allowed_channels` | Monthly Enterprise, Current |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
