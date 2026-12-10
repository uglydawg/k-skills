# Cyber Insurance Questionnaire Pack — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Prepares evidence for one client's cyber insurance questionnaire from Datto RMM, Autotask and IT Glue: antivirus and EDR, patching, encryption, admin rights, backups and documented plans, each with its source.

## What it never does

- Fill in or sign the questionnaire
- Claim compliance
- Run anything on a device or change anything

## How to ask

- `trifecta-cyber-insurance-questionnaire-pack`
- `trifecta-cyber-insurance-questionnaire-pack` with a scope or window named in plain words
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
