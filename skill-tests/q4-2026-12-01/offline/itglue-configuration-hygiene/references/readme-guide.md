# Configuration Hygiene — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds configurations with missing serial or MAC, duplicates, an archived status while the device is still online, and missing location or contact.

## What it never does

- Match on name
- Show passwords or secrets
- Run anything on a device or change anything

## How to ask

- `itglue-configuration-hygiene "Northwind Legal"`
- `itglue-configuration-hygiene "all active organisations"`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `require_identifier_types` | computers and servers |
| `bad_statuses` | archived, unknown, inactive, retired |
| `max_lookups` | 200 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
