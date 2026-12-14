# Timesheet Gap Check — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Lists the working days with no or little time per person, entries made late and entries without a summary. It sends nothing and changes nothing.

## What it never does

- Send a reminder
- Add or change a time entry
- Rank people by hours
- Run anything on a device or change anything

## How to ask

- `autotask-timesheet-gap-check` for last week
- `autotask-timesheet-gap-check "November 2026" holidays 2026-11-26`
- `autotask-timesheet-gap-check "last week" min_hours 7.5`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `start`, `end` | last full Monday to Friday |
| `people` | everyone who logs time |
| `workdays` | Monday to Friday |
| `holidays` | none |
| `min_hours` | 6 |
| `late_days` | 2 |
| `timezone` | the user's, else UTC |
| `top` | 25 |
| `max_rows` | 3,000 |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
