# SLA Forensics — guide

Version 0.3.0 · very early alpha · Kaseya Automation Content Team

## What it does

Explains SLA misses on Autotask tickets: which target was missed, by how much, and what the ticket history shows happened.

## What it never does

- Change tickets or SLA settings
- Run anything on a device or change anything

## How to ask

- `autotask-sla-forensics`
- `autotask-sla-forensics` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all tickets completed in the window that have an SLA, or the queues or companies the user names |
| `window` | last full month |
| `max_history` | 50 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
