# Job and Automation Run Review — guide

Version 0.2.0 · very early alpha · Kaseya Automation Content Team

## What it does

Reads the activity log for a device, a filter, a site or the account over a time window, counts job runs, and for jobs whose uid it has, reads the outcome and groups the failures by Component, site and error.

## What it never does

- Call a job failed or successful from the activity log alone
- Retry a rate-limited or timed-out call in a loop
- Pretend the window is longer than what was read
- Run anything on a device or change anything

## How to ask

- `drmm-job-and-automation-run-review "CAIT-AZ-SQL" window 2 days`
- `drmm-job-and-automation-run-review filter "All Windows Servers" window 3 days`
- `drmm-job-and-automation-run-review "the whole account" window 1 day`
- `drmm-job-and-automation-run-review job 77de78b9-103f-4c08-8fa1-e4ed8af384a3 on CAIT-AZ-SQL`
- Add `html` for a styled page.

## Parameters

| Parameter | Default |
|---|---|
| `scope` | required |
| `window` | 7 days |
| `job_uids` | none |
| `max_pages` | 10 |
| `max_job_status` | 25 |
| `bad_component_min_devices` | 3 |
| `bad_component_min_rate` | 0.5 |
| `repeat_min` | 2 |
| `timezone` | UTC |
| `html` | off |

## About the data

The activity log shows that a job was deployed to a device and when. It does not show whether the job worked or which Component it ran: the summary is cut off before that. The outcome comes from the job's status, which needs the job's uid. You get a uid from Run Quick Job's result block or from the Datto RMM console. Without one, the report counts job runs and says their outcome is not known.

The account-wide log is busy: one page of 50 rows covered about 12 hours on the test tenant. Scope to a device or a filter for a longer window.


## Tell us what is wrong

This is a very early alpha. Check results before acting on them, and report anything odd to the Kaseya Automation Content Team.
