# Site-to-Autotask Mapping Check — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reads every Datto RMM site and lists sites with no Autotask company, company IDs on more than one site, and pairs of sites whose names look like duplicates.

## What it never does

- Change a site's Autotask company
- Say a company ID is wrong or inactive in Autotask: it does not read Autotask
- Run anything on a device or change anything

## How to ask

- `drmm-site-to-autotask-mapping-check`
- `drmm-site-to-autotask-mapping-check names`
- `drmm-site-to-autotask-mapping-check similar 0.8`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `names` | off |
| `similar` | 0.85 |
| `html` | off |

## About the data

Each Datto RMM site stores one Autotask company ID. Datto RMM uses it to make Autotask tickets from alerts. A site with no ID cannot make tickets. ID `0` is the Autotask owner company, the MSP itself.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
