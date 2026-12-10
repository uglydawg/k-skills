# Close-out Sweep — guide

Version 0.1.1 · very early alpha · Kaseya Automation Content Team

## What it does

Finds open alerts whose problem is already over, with proof, links each to its ticket, and after your approval resolves the alerts and adds a proof note to the tickets.

## What it never does

- Resolve an alert without proof the condition is over
- Close a ticket
- Write anything before you approve the exact list
- Run anything without your yes to the exact preview
- Run on more than one device in a step
- Write or run its own scripts

## How to ask

- `trifecta-close-out-sweep "Northwind Legal"`
- `trifecta-close-out-sweep "the whole account" batch_cap 10`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `batch_cap` | 20 |
| `alert_age_days` | none |
| `timezone` | the user's |
| `html` | off |

## Approving the list

Every item has a checkbox, all ticked. Untick what you want to keep open. Your yes covers this exact list; if anything changes you are asked again.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
