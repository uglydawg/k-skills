# Shadow AI Inventory — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Matches device software lists against a catalogue of AI assistants and local model runners and gives counts per customer, per tool and per version, with a summary ready to hand over.

## What it never does

- Say an AI tool is in use or not allowed
- Edit the catalogue
- Claim the inventory is complete
- Run anything on a device or change anything

## How to ask

- `drmm-shadow-ai-inventory "the whole account"`
- `drmm-shadow-ai-inventory "Northwind Legal"`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `max_devices` | 150 |
| `catalogue_path` | bundled `scripts/catalogue.json` |
| `timezone` | the user's |
| `html` | off |

## About the catalogue

The catalogue is a file in the Skill (`scripts/catalogue.json`) with an owner and a date. A tool that is not in it is not found. Add entries to the file, or pass your own file with `catalogue_path`.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
