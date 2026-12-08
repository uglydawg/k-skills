# Smart Filter Builder — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Turns a plain-language description into Datto RMM device filter criteria, shows the criteria and the devices that match, and prepares the filter to save.

## What it never does

- Save or change a filter
- Act on the matching devices
- Run anything on a device or change anything

## How to ask

- `drmm-smart-filter-builder`
- `drmm-smart-filter-builder` with a scope or window named in plain words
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
