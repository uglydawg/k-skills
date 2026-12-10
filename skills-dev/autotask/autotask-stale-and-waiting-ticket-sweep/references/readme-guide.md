# Stale and Waiting Ticket Sweep — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds open tickets that have gone quiet, ranks them, and drafts a short nudge for each so a technician can post it. It posts and changes nothing.

## What it never does

- Post a note or change a ticket
- Count days or tickets itself
- Write anything into a draft that the ticket does not say
- Run anything on a device or change anything

## How to ask

- `autotask-stale-and-waiting-ticket-sweep "Northwind Legal"`
- `autotask-stale-and-waiting-ticket-sweep "Service Desk queue" quiet_days 5`
- `autotask-stale-and-waiting-ticket-sweep "all open tickets" max_tickets 500`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `quiet_days` | 3 |
| `waiting_days` | 2 |
| `closed_statuses` | the built-in Complete status |
| `max_tickets` | 300 |
| `waiting_customer_words`, `waiting_vendor_words` | built-in lists |
| `customer_replied_words` | built-in list |
| `timezone` | the user's |
| `html` | off |

## Why drafts only

The public note tool cannot choose between an internal and a customer-facing note. Until it can, you copy each draft into the ticket and choose yourself.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
