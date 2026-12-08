# Actions catalogue

Everything this skill may **propose** for a device is a **component that the account already has
and can run as a quick job** (`list_components` category `scripts`). Components are the MSP's
approved automation and may change the device. The skill never runs one: a proposed step becomes a
run request handed to `drmm-run-quick-job`, which checks, previews, asks for the yes and runs it.
Nothing else is proposed: no ad hoc commands, no scripts written or edited by the agent, no
component from outside the account.

Two kinds:
- **Diagnose** — reads the device. Some write their result to a UDF (said below). Still runs on a
  customer endpoint, so it needs a yes.
- **Fix** — changes the device. Needs a yes, with the impact stated in full.

Variable names below come from the ComStore scripts (3 Oct 2026). **The account's own component
definition decides**: use the `variables` (name, type, default) that `list_components` returns,
and never pass a variable the definition does not have. A component the account does not have is
a **suggestion only**: "download '[name]' from the ComStore to run this as a quick job".

**Never run:** any "Run Ad Hoc Command" component (PowerShell, Batch, Shell), or any component
that takes script or command text in a variable — that is how invented code would reach a device.

**Large-impact components** — the account may hold components that remove or reset the RMM agent,
isolate the device, change passwords or force a restart (seen in a live catalogue: "kill
aemagent", "AEMAgent Remover", "Reset Datto RMM Agent Settings", "Isolate Device from Network
[WIN]", "AD Password Rest", "Reboot Device [WIN]" with a forced timeout). They are the MSP's own
automation and the user decides: the skill does not propose them for a performance problem, but
when the user picks one, the preview opens with a bold warning naming the impact (the device may
drop out of RMM, the user may lose work, access may change) and the normal yes is required.

## Account components outside this catalogue

Accounts hold their own and older components (seen live: "Disk CleanUp [WIN]" with variables
`TEMPS`, `PREFETCH`, `SoftwareDistribution`; "DattoSize [WIN]" with `Drive`, `Threshold`;
"S.M.A.R.T Hard Drive Check"; "Physical Memory Audit"; "Show Missing Windows Updates"; "Get Agent
Version"). They may be offered when they fit the playbook:
- Use the account's name, UID and `variables` exactly.
- Take the impact from the component's own description, and label it "impact from the component's
  description — not in the skill's catalogue". When the description is empty or unclear, say so
  and describe only what the name implies; offer it as Diagnose only if the name says it reads
  (check, show, get, audit, list, report).

## Diagnose

| Step | Component (ComStore name) | Variables | What it reads | Writes / side effects |
|---|---|---|---|---|
| Hardware health check | **Hardware Check-In [WIN]** | `usrUDF` | OS support, TPM, battery wear, disk space and status, SSD or HDD, 30-day crash and shutdown score | Writes its summary to the chosen UDF — say which; calls endoflife.date from the device |
| Windows file health (scan only) | **Windows Check (DISM-SFC-CHKDSK) [WIN]** | `usrFixIssues` = `0` (scan only) | DISM health scan and SFC check | None with 0; heavy CPU and disk for up to an hour |
| What fills the disk | **Get Largest Files and Folders on Disk (DattoSize) [WIN]** | `usrDrives` (e.g. `C`), `usrDepth`, `usrUDF` empty | Largest folders and files | None when `usrUDF` is empty; minutes on large disks |
| Recent software installs | **List Software Installation Actions [WIN]** | — | MSI installs from the Application log | None |
| Scheduled tasks | **Export Scheduled Tasks List to StdOut [WIN]** | — | All scheduled tasks | None |
| Internet connection | **Internet Connection Checkup [WIN]** | `usrCustomPingSITE` (optional) | Connectivity, ping and a speed test with a bundled tool | Uses bandwidth for the speed test |
| RMM agent health | **Agent Health Direct-Check [WIN]** | `usrUDF` | Agent version, services and connectivity to the RMM platform | Writes to the chosen UDF; contacts the RMM update servers |
| Active power plan | **Audit Active Power Plan [WIN]** | `usrUDF` | The active Windows power plan | Writes to the chosen UDF |

When a diagnostic writes a UDF, ask which UDF number is free, or skip it; never pick one.

## Fix

| Fix | Component (ComStore name) | Variables (ComStore) | What changes | Disruption | Reversible |
|---|---|---|---|---|---|
| Free disk space | **Disk Cleanup [WIN]** | `usrBrowserCaches`, `usrCrashdumps`, `usrMinidump`, `usrPackagesFolder`, `usrPrefetch`, `usrRecycleBin`, `usrUpdateCache`, `usrWERLogs` | Deletes temporary and cache files. **`usrRecycleBin` empties the user's Recycle Bin — keep false unless the user agrees.** | None; browser sign-ins may be needed | No |
| Close a runaway app | **Close Application [WIN]** | `usrApplication`, `usrAction` | Ends the named process | **Unsaved work in that app is lost** | No |
| Ask the user to restart | **Display Branded Toast Notification/Reboot [WIN]** | `usrMessageTitle`, `usrMessageContent`, `usrShowRestart`, `usrAlert`, `usrHeroImgURL` (empty) | Shows a notification with a Restart button | The user chooses | Yes |
| Restart when Windows needs it | **Reboot if Required [WIN]** | — | Restarts **only if** a reboot is pending | **Restart — unsaved work is lost** | No |
| Repair Windows files | **Windows Check (DISM-SFC-CHKDSK) [WIN]** | `usrFixIssues` = `1` (repair) or `2` (repair and CHKDSK at next restart) | DISM and SFC repairs | Heavy CPU and disk for up to an hour; `2` needs a restart | No |
| Reset Windows Update | **Windows Update Toolkit [WIN]** | `usrResetWUA`, `usrClearWSUS`, `usrUpdateScan`, `usrUDF` (empty) | Resets Windows Update components and caches | Low | Partly |
| Clear DNS cache | **Clear DNS Cache [WIN]** | — | Flushes the resolver cache | None | Yes |
| Reset network stack | **Reset Network Stack [WIN]** | `usrAction`: `cancel` / `reset` / `resetReboot` | Resets Winsock and TCP/IP | **Network drops; `resetReboot` restarts; RMM may lose contact until it reconnects** | No |
| Clear stuck print jobs | **Printer Spooler - Clear and Restart [WIN]** | — | Stops the spooler, deletes queued jobs, starts it | **Queued print jobs are lost** | No |

## Suggestions (not run by this skill)

When no available component fits, describe the step in plain words for a technician or the user
— what to look at and why — **never as a command, script or registry path**. Examples of the
right register:

- "On the device, open Task Manager's Processes tab sorted by CPU while it is slow, and note the
  top two processes."
- "Check the laptop is on mains power and not in a battery-saver mode."
- "Ask the user which application feels slow, and since when."
