# Symptom playbooks

Map the user's question to one playbook (or two when the words point both ways, e.g. "slow
internet" → network first). Each playbook lists what to read (no approval), which hypotheses the
evidence can support, which diagnostics and fixes to offer, and suggestions. Diagnostics and fixes
are ComStore Components; they are proposed only when the account has them as quick jobs, and
they run only through `drmm-run-quick-job` (see `references/actions.md` for variables and
impact). This skill never runs one. Suggestions are described in words — never as
commands or code.

Evidence wording: say what was seen and where ("AEMAgent.exe topped 31 of 40 CPU alerts in the
last 24 hours"). A hypothesis needs at least one piece of evidence; with none, say "no evidence
yet" and lead with the diagnostic.

## Slow, freezing, hangs, high CPU or memory

**Read:** CPU and memory alerts (`perf_resource_usage_ctx` diagnostics = top-process lists) open
and resolved over 72 h; disk alerts; audit (RAM, cores, disk free, model); patch status and
`rebootRequired`; software list (security agents, sync clients, heavy apps); activity log for jobs
in the same hours.

| Hypothesis | Evidence that supports it |
|---|---|
| A process is eating CPU | The same process tops most CPU alert lists; name it and its share |
| The RMM agent itself (AEMAgent.exe, MonAgentCore.exe) | Agent processes top the lists — see "Agent load" below |
| Windows servicing (TiWorker, TrustedInstaller, MoUsoCoreWorker) | Servicing processes on top; reboot pending; patches approved-pending |
| Not enough memory | RAM below 8 GB for the workload; memory alerts; many large processes |
| Disk full or slow disk | System disk under 10 % free (audit) or disk alerts; a spinning disk (Hardware Check-In) |
| Too long since restart | `rebootRequired`, servicing processes in the alert lists, Hardware Check-In output |
| Too many startup items / sync clients | Software list with several sync, tray or updater apps; Export Scheduled Tasks output |
| Recently installed software | List Software Installation Actions shows installs just before the slowness began |
| Cloud instance limits | A burstable cloud size (e.g. AWS t2/t3/t4g, Azure B-series) in the audit model, and CPU alerts firing while every listed process is low — CPU credits may be exhausted; a hypothesis to check in the cloud console |
| Failing hardware | Hardware Check-In: disk status, battery wear, crash and shutdown score — say "hardware possible", hand off |

**Agent load.** When the RMM agent tops the process lists, the honest fix is not on the device:
check what jobs, audits or monitors run at those times (activity log), and tune the monitoring
policy (`drmm-alert-noise-review`). Never kill or restart the agent.

**Diagnose (components):** Hardware Check-In (hardware health, SSD or HDD, crash score) ·
Windows Check with `usrFixIssues` 0 (file health, scan only) · List Software Installation Actions
(what changed) · Export Scheduled Tasks List · Agent Health Direct-Check when the agent tops the
alert lists. No component shows live top processes: the CPU alerts' process lists are the evidence.

**Suggestions (words only):** watch Task Manager's CPU and memory columns while it is slow; check
power mode and mains power on laptops; ask which application is slow and since when.

**Fixes to offer:** Disk Cleanup · Close Application (a named runaway app, user warned) ·
Display Branded Toast Notification/Reboot (ask the user to restart) · Reboot if Required ·
Windows Check (DISM-SFC-CHKDSK) when servicing or crashes point at corruption.

**Verify:** read new CPU and memory alerts after an hour, or re-run the diagnostic that pointed at
the cause.

## Disk full or low space

**Read:** audit `logicalDisks`; disk alerts and when they began; software list (large apps,
sync clients); patch state (update cache).
**Diagnose:** "Get Largest Files and Folders on Disk (DattoSize)" component (read-only listing).
**Reading a folder-size listing** (DattoSize and similar):
- Some paths are the same data twice — `ProgramData` and `Users\All Users`, and often
  `System32` beside `SysWOW64`. Count each once and say so.
- `Windows\servicing\LCU` holding several `RollupFix` packages = old cumulative updates;
  `WinSxS\Temp\PendingRenames` = files waiting for a restart. Both point at **restart first**,
  then Windows' own component cleanup (a suggestion, in words, unless the account has a component
  for it).
- `Windows\SoftwareDistribution\Download` = update download cache → Disk Cleanup.
- The RMM agent's log archives (`CentraStage\AEMAgent\DataLog\Archives`) — never delete by
  hand; suggest checking the agent's log retention.
- Large files in the root of C: are usually the page file; the recovery partition folder and
  vendor images (cloud SDKs, tools) belong to the system or its owner — leave them.
- Give a "space you could get back" estimate as **up to** a number, from the folders a fix would
  touch; Windows decides what it keeps.
**Order of fixes:** when a reboot is pending and update leftovers fill the disk, restart first
(maintenance window; for a server the hostname must be typed), then Disk Cleanup. Do not propose
a forced-restart component for this — use "Reboot if Required" when the account has it, else
describe the restart in words.
**Fixes:** Disk Cleanup (Recycle Bin off unless the user agrees) · for a VM, extend the virtual
disk (outside RMM — say so).
**Verify:** audit free space (it updates with the next audit) or re-run DattoSize. Folder-size
scans on a full, small server take several minutes — expect the lengthy-job rechecks.

## Network, internet, Wi-Fi, VPN, "can't reach…"

**Read:** online state and drops (offline alerts, last seen); NICs in the audit; software list
(VPN clients, security agents with web filtering, proxies); activity log for recent changes.
**Diagnose (components):** Internet Connection Checkup (connectivity, ping, speed).
**Fixes:** Clear DNS Cache · Reset Network Stack (disconnects; may need a reboot — last resort).
**Suggestions (words only):** check whether other devices at the site have the same problem
(several offline alerts at once point at the site's network); check VPN client status; ask the
user whether it happens on another network.
**Verify:** re-run Internet Connection Checkup.

## Printing (includes the spooler reset)

Covers "can't print", "print queue stuck", "reset the print spooler" and "jobs will not clear". When
the user already names the cause ("reset the spooler on PCC-LT02"), skip the hypotheses: read the
evidence below once, then go straight to the fix step.

**Read:** audit `attachedDevices` (printers and drivers); spooler service alerts (open and
resolved, 72 h); software list (print management agents); activity log for printer or driver
changes and for earlier runs of the spooler Component on this device; patch status (a recent
update can break a driver).

| Hypothesis | Evidence that supports it |
|---|---|
| The print spooler is stuck or stopped | A spooler or print-service alert; "stuck" or "will not clear" in the question; no other fault found |
| A driver or printer change broke printing | A printer or driver entry changed or added just before the problem (activity log, audit); a patch landed the same day |
| The printer or the network, not the computer | Other computers at the site print fine (ask), the printer is not in `attachedDevices`, or the device was offline from the network |
| The same fault keeps coming back | The spooler Component already ran on this device in the last 14 days (activity log) — say so; a reset will not stop the repeat |

**Fixes:** Printer Spooler - Clear and Restart (one step, one device). It stops the spooler, deletes
every queued print job and starts it again, so **queued print jobs are lost**, for every user of the
computer or print server. Say that in the run request's "Why this Component" line, and ask the user
whether anything in the queue must be kept before handing over. Only propose it when the evidence
supports a stuck spooler or the user named it; for a driver or network cause give suggestions
instead.
**Verify:** the spooler alert clears and the user prints a test page. The audit cannot see the
queue, so say "cannot verify from RMM; ask the user to print a test page" and do not call the step
cleared.
**Suggestions (words only):** check the printer's own display for an error; check another computer
prints to the same printer; ask whether a driver or Windows update came just before.
**Offline or on a print server:** an offline device gets reading only. If the device is a Windows
server that shares the printers, say that the reset affects every user of those printers.

## Windows Update or patches failing

**Read:** `patch.status`, `list_patches` (failed or pending KBs), patch alerts with HRESULTs,
disk free, `rebootRequired`.
**Fixes:** Reboot if Required (when a reboot is pending) · Disk Cleanup (update cache, when disk is
low) · Windows Update Toolkit (reset Windows Update components) · Windows Check (DISM-SFC-CHKDSK).
**Verify:** `patch.status` after the next patch window → `drmm-patch-posture`.

## Crashes, blue screens, unexpected restarts

**Read:** event-log alerts (Kernel-Power 41, EventLog 6008, BugCheck), uptime gaps, patch
installs and jobs just before (activity log) → `drmm-device-timeline` for the sequence.
**Diagnose (components):** Hardware Check-In (crash and shutdown score) · Windows Check scan ·
List Software Installation Actions. The order of events → `drmm-device-timeline`.
**Fixes:** Windows Check (DISM-SFC-CHKDSK) · driver or hardware work is outside RMM — say so.

## A service is stopped or keeps stopping

**Read:** open and resolved alerts that name a service (stopped service, service failed to start,
Service Control Manager events), with times, so a single stop is told from a repeating one;
`rebootRequired` and uptime (a service set to start late may simply not be up yet after a
restart); disk free (a full system disk stops services); patch installs and jobs just before
(activity log, `drmm-device-timeline` for the sequence); the software list (the product the
service belongs to, and whether it was just updated or removed); the audit's services list if
the audit carries one.

| Hypothesis | Evidence that supports it |
|---|---|
| A one-off stop | One alert, no repeats, and the service is running again (a later resolved alert) |
| A crash loop | The same service stops several times within hours (count from the alert list, never estimated) |
| Stopped by a restart or patch | Alert times follow a restart or a patch install; `rebootRequired` is true |
| Start-up timing | The device restarted minutes before; the service is set to start late |
| The system disk is full | System disk under 10 % free (audit) or disk alerts at the same time |
| The product was updated or removed | Software list or the activity log shows the product changed just before |

**Diagnose (Components):** Windows Check with `usrFixIssues` 0 (file health, scan only) when
crashes point at corruption · Agent Health Direct-Check when the service is an RMM agent service.
**Fixes to offer:** the account's own Component that restarts a named service, if it has one
(look in `list_components` for names with "Service" or "Restart", category `scripts`, and use
its name, UID and variables exactly) · Reboot if Required when a restart is pending · Disk
Cleanup when the disk is full · Printer Spooler - Clear and Restart when the service is the print
spooler. No ComStore Component in the local copy of 271 scripts restarts a service by name, and
"Monitor Stopped Automatic Services" is a monitor, which is never run as a step. With no fitting
Component the fix is a suggestion in words.
**Suggestions (words only):** restart the service from the device's Services console, and check
its recovery settings; for a crash loop, note the stop times and open a ticket with the vendor of
the product.
**Verify:** read the alerts for that service after the next monitor cycle; the stopped-service
alert clears or does not repeat. A crash loop needs a longer look: hand to a technician.

## The device is offline, or the agent keeps dropping (not checking in)

**Read:** `online` (the flag; `lastSeen` is the last connection and only means something while
the device is offline); offline alerts and their pattern (one long drop, or many short ones, or
every night); the other devices at the same site (one device, or the whole site?); the agent
version from the audit; the software list (a security or VPN product installed just before it
began); the activity log (jobs or changes just before); patch state and `rebootRequired`.

| Hypothesis | Evidence that supports it |
|---|---|
| The site's network or internet is down | Several devices at the site went offline in the same minutes — say how many, from the device list |
| The device is switched off, asleep or travelling | Offline every night or weekend, or a laptop; drops line up with working hours |
| The agent service stopped or crashed | The device was online until a quiet drop, no site-wide pattern, and agent-related alerts or a stopped-service alert |
| The agent is far behind | The audit's agent version is older than the newest in use at the site |
| A security or network product blocks the agent | A security, VPN or firewall product installed just before the drops (software list, activity log) |
| The device is gone (retired, replaced, a duplicate record) | Offline for weeks, no alerts, a same-named device online at the site → hand off to `drmm-stale-and-ghost-devices` |

**Offline:** no job can run. Read and suggest only. Report last-known state, with the date of the
last connection; never present it as current. Say what a person can check on site (power, network
cable or Wi-Fi, whether the device is on and signed in). **Online but dropping:** Agent Health
Direct-Check is a Diagnose step (agent version, services, connectivity to the RMM platform).
Never propose a Component that removes, resets or kills the agent for this: that is a technician
decision in the portal, and a large-impact step.

**Suggestions (words only):** confirm with the client whether the device is in use and on the
network; check the agent's service on the device; look at the site's internet; reinstall the agent
from the portal only as a technician's decision.
**Verify:** `online` stays true for an hour and the last connection moves; Agent Health
Direct-Check output after a fix.

## Anything else

Read the general picture (as Device Quick Look does), state what the evidence shows, offer the
diagnostic components that fit, describe other checks in words, and ask one clarifying question.
