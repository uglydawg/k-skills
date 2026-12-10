# Example output — Device Troubleshooter

From a live read-only run against a Datto RMM sandbox account on 3 Oct 2026 (names replaced; the
numbers are real). It shows the first report; after "run 1" the skill hands the step to Run Quick Job,
which shows the preview, waits for the yes, runs the job and sends the result back, and the
report then adds a "Jobs run" table. The read phase and report were recorded with v0.2.1 and
are unchanged in v0.3.0 apart from the lines marked below. Match this shape; never copy its numbers.
Prompt: *drmm-device-troubleshooter "HF-VD022" "Why is this computer so slow"*

**Start-up note** — its own chat message, before the first Datto RMM call:

```
Device Troubleshooter v0.3.0 · last updated 18 Nov 2026 · reads first, never acts itself · Datto RMM
Developer note: alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the device's alerts, hardware, patches, software and recent activity. Nothing runs on the device unless you approve it, one step at a time, in Run Quick Job.
Tip: say "drmm-device-troubleshooter readme" for the full guide and all parameters.
```

**Report:**

# Device Troubleshooter: HF-VD022 — "Why is this computer so slow"
**3 Oct 2026, 15:20 CEST** · Desktop (Azure Virtual Desktop session host) · Hillford Freight · online · logged on: none reported

## 🟠 Most likely: the Datto RMM agent is using the CPU — confidence high
**AEMAgent.exe (the Datto RMM agent) tops 47 of the 50 latest CPU alerts**, at up to **45 %**, on a virtual machine with only **2 vCPUs**. Windows servicing and agent-launched PowerShell add load in the same minutes.

---

## Evidence
- **The RMM agent is on top** — first in 47 of 50 resolved CPU alerts between 09:11 and 09:35 today (24–45 % in the busiest minutes), first in the open alerts from 08:02–08:12, and at 73 % on 30 Sep 06:26.
- **A small machine** — 2 vCPUs (Intel Xeon E5-2673 v4) and 16 GB memory, running as an Azure Virtual Desktop session host.
- **Many management agents on 2 vCPUs** — Datto RMM, Azure Monitor (MonAgentCore.exe, 11–12 % twice in the open alerts), Microsoft Defender for Endpoint (SenseNdr.exe), CrowdStrike Falcon, Intune and the GlobalProtect VPN client.
- **Windows servicing in one burst** — TiWorker.exe second in 6 alerts (up to 19 %) at 09:12–09:13; the September cumulative update (KB5129195) is installed and no reboot is pending.
- **Not disk or memory** — C: 90.6 GB free (71.6 %), D: 29.0 GB free (90.8 %); no memory alerts.

## Other possibilities
- **The VM is too small for its load** (medium) — confirmed if it is also slow while the agent is quiet.
- **An RMM job or audit running PowerShell** (medium) — powershell.exe sits at 4–11 % beside the agent in most alerts; the device's job history for this morning would show which component.
- **Windows servicing** (low) — only one burst; confirmed if bursts line up with patch windows.

---

## Next steps
| # | Step | Kind | Component | Impact | Status |
|---|---|---|---|---|---|
| 1 | Check the RMM agent's version | Diagnose | Get Agent Version — in your account | Reads only (impact from the name — the component has no description) | Needs your yes |
| 2 | See which jobs, audits or monitors ran 08:00–09:40 | Suggestion | — | In the portal, open the device's job and audit history for this morning and compare it with the alert bursts | For a technician |
| 3 | Stop the CPU monitor alerting on the agent's own load | Handoff | drmm-alert-noise-review | Tune the policy: a duration, a higher threshold, or excluding the agent | — |
| 4 | Give the session host more CPU | Suggestion | — | Move the VM to a size with 4 or more vCPUs, or reduce the agents on it | For a technician |
| 5 | Check the 3 disk alerts from 30 Sep | Suggestion | — | The audit shows plenty of free space; review them in the portal | For a technician |

**To run a step:** reply "run 1". It opens in Run Quick Job, which shows exactly what will run on HF-VD022 and waits for your yes.

## Start with
Run 1: read the RMM agent's version, then look at which jobs ran 08:00–09:40.

## Ask next
- Which other devices at Hillford Freight have the agent on top of the CPU alerts? (`drmm-alert-noise-review`)
- What changed on HF-VD022 this week? (`drmm-device-timeline`)

---

## Data you shouldn't trust
- **Short alert history** — the CPU monitor fills a page of 50 resolved alerts in 24 minutes, so "the latest 50" covers 09:11–09:35 only.
- **Activity log not available** in this test account — whether an RMM job was running cannot be read from RMM.
- **Open disk alerts disagree with the audit** — 3 disk alerts from 30 Sep, while both volumes have over 70 % free.

---

## Coverage
| Area | Status |
|---|---|
| Device · Hardware · Patches · Software | Read: online, 2 vCPUs, 16 GB; 12 patches (1 pending, Defender definitions); 20 applications |
| Alerts | Open alerts read; 50 resolved (09:11–09:35 today) |
| Activity | Not available in this test account |
| Components | 400 of the catalogue read (8 pages). Current ComStore versions of the playbook's components are not in this account; older equivalents found: Disk CleanUp [WIN], DattoSize [WIN], S.M.A.R.T Hard Drive Check, Get Agent Version |

72 hours, Europe/Stockholm (from your location) · 14 read-only calls, 0 runs handed to Run Quick Job · Device Troubleshooter v0.3.0 (alpha)
Nothing ran from this skill: every job runs only after an explicit yes in Run Quick Job.


**When the user replies "run 1"** — the run request the skill writes and hands to Run Quick Job
(illustrative; the preview and the yes are Run Quick Job's, see its `example-output.md`):

```
Run request
From: drmm-device-troubleshooter v0.3.0
Device: HF-VD022 · UID [device_uid] · site Hillford Freight
Component: Get Agent Version · UID 14c13eb4-…
Variables: none
Finding: the RMM agent (AEMAgent.exe) tops 47 of the 50 latest CPU alerts on HF-VD022
Verify with: the agent version in the audit, against the newest version in use at the site
Why this Component: reads the agent version without changing anything
Read at: 3 Oct 2026 15:20 CEST
```

---

## Acting run (live, 4 Oct 2026, v0.2.1)

A second live run on a sandbox server (names replaced, numbers real), showing the steps after the
report. Prompt: *drmm-device-troubleshooter "APP-SRV03" "Why is this computer so slow"* — a Windows
Server 2022 cloud VM with 1 core, 4 GB memory, C: 5.3 % free and a restart pending.

**Most likely:** 🔴 the server is short of disk space and memory, with a restart pending —
confidence medium-high. The RMM agent tops the CPU alerts but at low shares; the instance is a
burstable cloud size, so CPU credits are listed as a hypothesis for the cloud console.

In v0.2.1 the skill itself previewed each step. From v0.3.0 Run Quick Job does it, in the same way. Each step was previewed, confirmed with the card's Run button (it sends "Yes, run [step] on
[hostname] (preview [request_id])"), matched against the latest preview, then run:

## Jobs run
| Time | Step | Component | Job | Result |
|---|---|---|---|---|
| 4 Oct 09:41 | 1 | Get Agent Version | `27327c40…` | Ran, no result — the old component could not find its registry value |
| 4 Oct 09:47 | 2 | DattoSize [WIN] · Drive C:, Threshold 25 | `16469210…` | Success after ~5 min (lengthy-job rechecks) |

**What DattoSize showed:** ~5.1 GB of old cumulative update packages and 1.1 GB of files waiting
for the restart; 551 MB of update download cache; 771 MB of RMM agent log archives (counted once —
the same folder also appears under "All Users").

## Next steps
| # | Step | Kind | Component | Impact | Status |
|---|---|---|---|---|---|
| 1 | Restart the server in a maintenance window | Suggestion | Reboot if Required — not found in the pages read | Restart — clears files waiting for it and the reboot flag | For a technician |
| 2 | Free disk space after the restart | Fix | Disk CleanUp [WIN] — in your account | Deletes temp, prefetch, update download cache, temporary internet files; .dmp off; not reversible | Needs your yes |
| 3 | Remove old update packages | Suggestion | — | Windows' own component cleanup, after the restart | For a technician |
| 4 | Grow the disk or the instance | Suggestion | — | In the cloud console | For a technician |

Space you could get back: **up to about 6.7 GB** (5.8 % → ~19 % free).
