# Alert-to-PSA Delivery Health — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reads open alerts (and resolved alerts on request) and shows which ones made a PSA ticket, which failed to, which have no ticket rule, and which had webhook errors, by site and monitor type.

## What it never does

- Say why a ticket or webhook failed: the connector gives no error text
- Call an alert with no ticket rule a failure
- Run anything on a device or change anything

## How to ask

- `drmm-alert-to-psa-delivery-health`
- `drmm-alert-to-psa-delivery-health site Lab West`
- `drmm-alert-to-psa-delivery-health status open and resolved max_pages 4`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the account |
| `status` | open |
| `max_pages` | 10 |
| `review_priorities` | Critical, High |
| `top_sites` | 20 |
| `html` | off |

## About the data

Each alert carries an `actions` list: what Datto RMM did when the alert fired (made a ticket, ran a webhook, sent an email, ran a Component). This Skill reads only that list and `ticketNumber`. It does not read the PSA, so it cannot see a ticket that was made and later deleted.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
