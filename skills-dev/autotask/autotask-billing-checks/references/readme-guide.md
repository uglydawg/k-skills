# Billing Checks — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Checks Autotask time entries before invoicing for entries that may bill wrongly or not at all: no contract, an ended contract, nothing to bill, or no approval.

## What it never does

- Change entries or post invoices
- Run anything on a device or change anything

## How to ask

- `autotask-billing-checks`
- `autotask-billing-checks` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all open tickets the user can see, or the queues or companies the user names |
| `window` | this month to date |
| `approve_days` | 7 |
| `max_hours` | 8 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
