# RMM, Directory and Documentation Reconciliation — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reconciles one client's devices across Datto RMM, Active Directory and IT Glue, and lists what each one is missing.

## What it never does

- Create, delete or edit records
- Run anything on a device or change anything

## How to ask

- `trifecta-rmm-directory-and-documentation-reconciliation`
- `trifecta-rmm-directory-and-documentation-reconciliation` with a scope or window named in plain words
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
