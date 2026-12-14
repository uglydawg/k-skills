# Resolution Note Writer — guide

Version 0.3.0 · very early alpha · Kaseya Automation Content Team

## What it does

Writes resolution notes for Autotask tickets that are done or ready to close, from the notes, time entries and the ticket history.

## What it never does

- Close or reopen a ticket
- Invent a root cause
- Write anything without your yes to the exact text and record
- Send anything to a customer

## How to ask

- `autotask-resolution-note-writer`
- `autotask-resolution-note-writer` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all finished and ready-to-close tickets, or the queues or companies the user names |
| `window` | 7 days |
| `quiet_days` | 3 |
| `min_words` | 5 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
