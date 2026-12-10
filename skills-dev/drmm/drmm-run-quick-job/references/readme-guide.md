# Run Quick Job — guide

Version 0.1.0 · very early alpha · Kaseya Automation Content Team

Use this only in readme mode. Call no Datto RMM tools; this file is the guide. Print the first two lines and the last line of the start-up note from `SKILL.md`, then this guide.

## What it does

Runs one approved Component on one Datto RMM device, after your yes, and checks whether the problem went away.

1. **Check.** The Component is in your account's approved library, the device is online right now, and the Component supports the device's operating system. The first check that fails ends the run.
2. **Preview.** You see what will run, on which device, with which variables, what it changes and who it disturbs.
3. **Your yes.** It names this Component, this device and this preview. For a server and a disruptive step you also type the hostname.
4. **Run and watch.** The job runs as a Quick Job. The Skill checks its status until it finishes.
5. **Verify.** The Skill reads the same field that showed the problem and says: cleared, unchanged, or cannot verify.

## What it never does

- Run anything without your yes to the exact preview
- Write, edit or run its own scripts, or pass command text in a variable
- Run a Component that is not in your account, or a "Run Ad Hoc Command" Component
- Run on a site, a group or more than one device
- Run on an offline device
- Resolve alerts, change tickets, delete records, change policies or publish automation
- Retry a failed job on its own

## When to use it, and when not

- You know what to run and on which device: use it.
- Another Skill found a fix and handed it over: it opens here.
- You do not know what is wrong: `drmm-device-troubleshooter` or `drmm-device-quick-look`.
- Many devices: run it once per device, or find them first with `drmm-morning-pulse` or the Skill that found the problem.

## How to ask

- `drmm-run-quick-job "NWL-SRV01" "Reboot if Required"` — a Component on a device
- `drmm-run-quick-job "CAIT-B-WS01" "Disk Cleanup" finding "C: free space 4 %"` — with the finding to check
- `run 1` — after another Skill's report, run its step 1 (it opens here and shows the preview)

## Parameters

| Parameter | Default |
|---|---|
| `device` | required |
| `component` | required |
| `variables` | the account's defaults |
| `finding` | from the handover, else asked once |
| `reason` | from the handover |
| `timezone` | yours, else UTC |
| `html` | off |

## Output

Verdict · The run (six steps, one line each) · Start with · Ask next · Jobs run · Coverage.

## Approving a step

Reply yes or press Run only when the preview names the right Component, device and preview ID. A preview left for 10 minutes is stale and needs a new one. Changing the device, the Component or a variable is a new preview and a new yes.

## Known limits

- The yes reaches the connector through the chat; the activity log shows the job and the API user, not who approved.
- Job output can be limited or cut off.
- Old Components can report success without a result.
- Windows first.
- Not yet run against a live tenant.

## Developer note

Author: Kaseya Automation Content Team. Stage: alpha. Output and parameters may change between versions. Check results before acting on them, and report anything odd.
