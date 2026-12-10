# Documentation Coverage League — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Counts documents and configurations for every organisation, ranks them, and lists the ones with none and the ones with nothing updated for a year.

## What it never does

- Read or show document contents, passwords or secrets
- Call a count "quality"
- Run anything on a device or change anything

## How to ask

- `itglue-documentation-coverage-league`
- `itglue-documentation-coverage-league stale_months 6`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all active organisations |
| `stale_months` | 12 |
| `include_inactive` | off |
| `max_orgs` | all |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
