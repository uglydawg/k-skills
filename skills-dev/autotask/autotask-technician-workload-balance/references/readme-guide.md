# Technician Workload Balance — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Shows how open tickets and planned project hours are spread over your technicians, who is well above the middle, and which work has no owner. It reassigns nothing.

## What it never does

- Reassign a ticket or a task
- Judge how well someone works
- Guess who is on leave or who has the skills
- Run anything on a device or change anything

## How to ask

- `autotask-technician-workload-balance`
- `autotask-technician-workload-balance "Service Desk queue"`
- `autotask-technician-workload-balance horizon_days 7 hours_per_day 5`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all open work |
| `heavy_factor` | 1.5 |
| `min_tickets` | 5 |
| `horizon_days` | 14 |
| `hours_per_day` | 6 |
| `workdays` | Monday to Friday |
| `timezone` | the user's, else UTC |
| `top` | 25 |
| `max_rows` | 3,000 |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
