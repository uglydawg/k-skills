# Recurring Service Margin Check — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Lists recurring services sold below cost, at cost or under your margin floor, with the monthly amount, and the lines where Autotask holds no cost. It changes no price.

## What it never does

- Change a price or a cost
- Count a line without a cost as profit
- Tell you what to charge
- Run anything on a device or change anything

## How to ask

- `autotask-recurring-service-margin-check`
- `autotask-recurring-service-margin-check "Northwind Legal"`
- `autotask-recurring-service-margin-check margin_floor 30`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | all active contracts |
| `margin_floor` | 20 |
| `top` | 25 |
| `max_rows` | 3,000 |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
