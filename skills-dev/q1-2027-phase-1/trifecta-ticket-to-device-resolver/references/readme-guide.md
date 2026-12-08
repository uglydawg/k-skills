# Ticket-to-Device Resolver — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds the Datto RMM device behind an Autotask ticket from the configuration item, hostnames in the text, the contact's devices and the company.

## What it never does

- Link the ticket to a device itself
- Guess across companies
- Run anything on a device or change anything

## How to ask

- `trifecta-ticket-to-device-resolver`
- `trifecta-ticket-to-device-resolver` with a scope or window named in plain words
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
