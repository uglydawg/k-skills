# QBR Pack Builder — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Builds a quarterly business review pack for one client from Datto RMM device health, Autotask tickets and SLA, and IT Glue documentation.

## What it never does

- Send the pack to the client
- Run anything on a device or change anything

## How to ask

- `trifecta-qbr-pack-builder`
- `trifecta-qbr-pack-builder` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `window` | 7 days |
| `window` | last full quarter |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
