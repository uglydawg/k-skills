# Repeat Contact and Duplicate Ticket Finder — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds contacts who keep raising the same issue, contacts with many tickets open at once, and open tickets that look like duplicates, and says which ticket to keep. It merges nothing.

## What it never does

- Merge or change a ticket
- Mix tickets from two customers
- Call two tickets duplicates on wording alone without showing both titles
- Run anything on a device or change anything

## How to ask

- `autotask-repeat-contact-and-duplicate-ticket-finder "Northwind Legal"`
- `autotask-repeat-contact-and-duplicate-ticket-finder "all customers" window_days 14 repeat_threshold 2`
- `autotask-repeat-contact-and-duplicate-ticket-finder "Northwind Legal" similarity 0.4`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `window_days` | 30 |
| `repeat_threshold` | 3 |
| `open_threshold` | 3 |
| `dup_window_days` | 7 |
| `similarity` | 0.5 |
| `closed_statuses` | the built-in Complete status |
| `max_tickets` | 500 |
| `timezone` | the user's |
| `html` | off |

## About the matches

Two tickets look alike when their titles share enough words, or when they are on the same device and share half as many. This is a signal, not proof: the Skill shows both titles so you decide.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
