# Repeat Alert to Problem Ticket — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds alerts that repeat across a device or a client and drafts one Autotask problem ticket for each repeating pattern, linking the incident tickets.

## What it never does

- Create a ticket without approval
- Merge incident tickets
- Write anything without your yes to the exact text and record
- Send anything to a customer

## How to ask

- `trifecta-repeat-alert-to-problem-ticket`
- `trifecta-repeat-alert-to-problem-ticket` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `window` | 7 days |
| `min_repeats` | 5 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
