# Stale Document Review — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds IT Glue documents that are out of date, ranked by age and by whether they describe something that has changed.

## What it never does

- Edit or archive documents
- Run anything on a device or change anything

## How to ask

- `itglue-stale-document-review`
- `itglue-stale-document-review` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all active organisations, or the ones the user names |
| `stale_days` | 365 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
