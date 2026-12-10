# Runbook Finder — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds the IT Glue runbooks, documents and flexible assets that match a technician's task for one organisation, ranked by match and freshness.

## What it never does

- Open or show passwords
- Edit a document
- Run anything on a device or change anything

## How to ask

- `itglue-runbook-finder`
- `itglue-runbook-finder` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all active organisations, or the ones the user names |
| `keywords` | from the question |
| `fresh_days` | 365 |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
