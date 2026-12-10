# Local Admin Audit — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Audits local administrator accounts on Datto RMM devices against an allowed list.

## What it never does

- Remove or add accounts
- Show passwords
- Run anything on a device or change anything

## How to ask

- `drmm-local-admin-audit`
- `drmm-local-admin-audit` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the whole account, or the sites the user names |
| `allowed_admins` | Administrator, the MSP's admin account |
| `max_admins` | 2 |
| `admins_udf` | none |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
