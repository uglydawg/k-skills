# Encryption Coverage — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reports disk encryption coverage across Datto RMM devices, laptops and servers first.

## What it never does

- Show recovery keys
- Start encryption
- Run anything on a device or change anything

## How to ask

- `drmm-encryption-coverage`
- `drmm-encryption-coverage` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the whole account, or the sites the user names |
| `encryption_udf` | none |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
