# Network Discovery and Unmanaged Device Finder — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

## What it does

Finds devices that network discovery or Active Directory sees but Datto RMM does not manage, per site.

## What it never does

- Deploy agents
- Show MAC or IP addresses
- Run anything on a device or change anything

## How to ask

- `drmm-network-discovery-and-unmanaged-device-finder`
- `drmm-network-discovery-and-unmanaged-device-finder` with a scope or window named in plain words
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the whole account, or the sites the user names |
| `top` | 25 |
| `timezone` | the user's |
| `html` | off |

## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
