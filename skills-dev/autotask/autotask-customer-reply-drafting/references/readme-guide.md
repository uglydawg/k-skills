# Customer Reply Drafting — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Drafts customer replies for Autotask tickets that are waiting on the MSP, from the ticket, its notes and the contact.

## What it never does

- Post a note or email a customer itself
- Promise a fix time the notes do not support
- Write anything without your yes to the exact text and record
- Send anything to a customer

## How to ask

- `autotask-customer-reply-drafting`
- `autotask-customer-reply-drafting` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all open tickets the user can see, or the queues or companies the user names |
| `window` | 7 days |
| `warn_hours` | 4 |
| `waiting_hours` | 24 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
