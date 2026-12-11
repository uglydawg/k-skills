# Backup Coverage and Failure Review — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reads each device's software list in a site, filter or device and lists devices with no backup agent found, devices with two backup products, and backup alerts.

## What it never does

- Say a device is not backed up: only that no backup agent was found
- Say a backup succeeded: it reads no backup job results
- Run anything on a device or change anything

## How to ask

- `drmm-backup-coverage-and-failure-review site "Head Office"`
- `drmm-backup-coverage-and-failure-review filter "All Server O/S"`
- `drmm-backup-coverage-and-failure-review device SQL01 resolved`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `max_pages_per_device` | 4 |
| `agents` | the built-in list |
| `ignore` | none |
| `resolved` | off |
| `html` | off |

## About the data

Datto RMM lists installed software per device, name and version only. This Skill looks for backup agent names in that list. It cannot see host-level backup (a hypervisor or appliance backing up a virtual machine), backup job results or the last good backup time; check the backup product's own portal for those. One call per device: a large site takes minutes.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
