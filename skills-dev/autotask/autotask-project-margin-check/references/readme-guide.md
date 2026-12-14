# Project Margin Check — guide

Version 0.3.0 · very early alpha · Kaseya Automation Content Team

## What it does

Checks Autotask projects for hours over estimate, overdue tasks, a passed end date and a planned margin below the MSP's floor.

## What it never does

- Change projects or budgets
- Run anything on a device or change anything

## How to ask

- `autotask-project-margin-check`
- `autotask-project-margin-check` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all open projects except templates and proposals, or the companies the user names |
| `margin_floor` | 30 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
