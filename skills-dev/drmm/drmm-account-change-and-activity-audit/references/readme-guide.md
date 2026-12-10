# Account Change and Activity Audit — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reads the activity log for the account, a filter or a device over a time window, and groups it by user, action and device, with a review list of API key, user, role, policy edit, delete and security actions, and a count of remote sessions.

## What it never does

- Show source IP addresses
- Say who ran a job or changed a device when the row has no actor
- Pretend the window is longer than what was read
- Run anything on a device or change anything

## How to ask

- `drmm-account-change-and-activity-audit`
- `drmm-account-change-and-activity-audit window 3 days`
- `drmm-account-change-and-activity-audit actor tech@example.com window 7 days`
- `drmm-account-change-and-activity-audit filter "All Windows Servers" window 2 days`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | the account |
| `window` | 1 day |
| `max_pages` | 10 |
| `flag_terms` | api, key, password, permission, role, mfa, 2fa, delete, user., security, policy.edit |
| `actor` | none |
| `timezone` | UTC |
| `html` | off |

## About the data

The activity log records user actions (logins, logouts, API key generation, user changes) and device events (agent tasks, job deployments, patch runs). User rows and remote-session rows say who did it. Job, patch and agent rows do not name the technician, so this Skill cannot say who ran a job.

The log returns the oldest rows first and 50 per page. One account-wide page covered about 12 hours on the test tenant, so the report always prints how much of the window it read. Use a short window, or a filter or device, to read further back.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
