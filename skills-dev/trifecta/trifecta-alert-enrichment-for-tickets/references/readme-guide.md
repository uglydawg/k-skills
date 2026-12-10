# Alert Enrichment for Tickets — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Enriches Autotask tickets created from Datto RMM alerts with the device's state now, its recent alerts and its IT Glue configuration, as a draft internal note.

## What it never does

- Post notes without approval
- Change ticket status
- Write anything without your yes to the exact text and record
- Send anything to a customer

## How to ask

- `trifecta-alert-enrichment-for-tickets`
- `trifecta-alert-enrichment-for-tickets` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `window` | 7 days |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
