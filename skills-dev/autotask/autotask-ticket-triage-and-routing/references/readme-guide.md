# Ticket Triage and Routing — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Looks at a new ticket and the same company's earlier tickets, and proposes the queue, issue type, owner and priority that fit, showing which earlier tickets it learned from and how they were fixed. It never changes the ticket.

## What it never does

- Change a ticket or add a note
- Use another customer's tickets
- Propose a value that the company's history does not support
- Run anything on a device or change anything

## How to ask

- `autotask-ticket-triage-and-routing T20261029.0012`
- `autotask-ticket-triage-and-routing new max_tickets 5`
- `autotask-ticket-triage-and-routing 48211 escalate_at 3`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `ticket` | required |
| `max_tickets` | 10 |
| `history_days` | 180 |
| `escalate_at` | 2 |
| `urgent_words` | built-in short list |
| `timezone` | the user's |
| `html` | off |

## About the proposals

Every proposal says how many earlier tickets back it ("3 of 4"). With fewer than two, the Skill says there is not enough history and proposes nothing for that field.

## Applying

This Skill changes nothing. Reply "apply" and `autotask-guarded-changes` shows the exact update, old value to new, and waits for your yes.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
