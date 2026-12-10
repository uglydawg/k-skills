# Contract-to-Device Reconciliation — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Compares the devices each client is billed for in Autotask contracts with the devices Datto RMM manages, per client.

## What it never does

- Change contracts or invoices
- Run anything on a device or change anything

## How to ask

- `trifecta-contract-to-device-reconciliation`
- `trifecta-contract-to-device-reconciliation` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required: all clients, one client, one user or one device |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
