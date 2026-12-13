# Contract Usage and Renewal Watch — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Watches Autotask contracts for renewals coming up and, where the hours bought are known, block hours running out.

## What it never does

- Change or renew contracts
- Run anything on a device or change anything

## How to ask

- `autotask-contract-usage-and-renewal-watch`
- `autotask-contract-usage-and-renewal-watch` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all open tickets the user can see, or the queues or companies the user names |
| `renew_days` | 60 |
| `usage_pct` | 90 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
