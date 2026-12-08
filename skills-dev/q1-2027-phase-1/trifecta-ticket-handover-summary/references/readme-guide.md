# Ticket Handover Summary — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Writes a handover summary for one ticket or a set of tickets: where it stands, what was tried, the device's state now, the relevant documentation and the next step.

## What it never does

- Reassign tickets
- Post notes
- Run anything on a device or change anything

## How to ask

- `trifecta-ticket-handover-summary`
- `trifecta-ticket-handover-summary` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `shift_hours` | 8 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
