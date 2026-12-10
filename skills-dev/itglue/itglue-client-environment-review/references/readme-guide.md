# Client Environment Review — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reviews one client's environment in IT Glue: configurations by type, warranty, staleness, contacts and documents, with the gaps ranked.

## What it never does

- Edit configurations
- Show passwords
- Run anything on a device or change anything

## How to ask

- `itglue-client-environment-review`
- `itglue-client-environment-review` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all active organisations, or the ones the user names |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
