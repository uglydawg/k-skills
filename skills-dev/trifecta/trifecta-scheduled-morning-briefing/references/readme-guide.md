# Scheduled Morning Briefing — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Builds a morning briefing across all clients from Datto RMM alerts, Autotask tickets and IT Glue: what broke overnight, what is about to breach, and what to start with.

## What it never does

- Post or email the briefing
- Run anything on a device or change anything

## How to ask

- `trifecta-scheduled-morning-briefing`
- `trifecta-scheduled-morning-briefing` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `since` | 18:00 yesterday |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
