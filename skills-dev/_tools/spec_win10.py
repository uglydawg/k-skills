SPEC = dict(
    name="drmm-windows-10-exit-planner", quarter="q4-2026", title="Windows 10 Exit Planner", acts=False, script="win10_exit.py",
    version="0.2.0", date="2026-12-09", date_human="9 Dec 2026", first_release=("0.1.0", "29 Oct 2026"),
    execution="read only",
    question="Which devices still run Windows 10, which can move to Windows 11, which are blocked and why, and in what order?",
    desc=("Read-only plan for the Windows 10 devices still in a Datto RMM account or chosen sites, now that Windows 10 support has ended. Opens with a start-up note (version, expected wait). Lists each Windows 10 workstation with what blocks the move to Windows 11 from the hardware audit (memory, cores, system disk), a cautious hint from the processor name, and any Windows 11 readiness result the user supplies; groups them by site, orders the moves (ready first, unknown next, blocked last) and says what the connector cannot see, including TPM, Secure Boot, prior readiness results and extended security update enrolment, with a bundled script doing the counting. "
          "Servers are left to the OS lifecycle Skill. Use this whenever the user asks which devices still run Windows 10, which can upgrade to Windows 11, what blocks an upgrade, or to plan the Windows 10 exit for a customer. For the end-of-support dates of every OS, use drmm-os-lifecycle."),
    starting="reading the Windows 10 devices and their hardware audits for [scope]. Expect [a minute | several minutes]. This Skill only reads.",
    params=[["`scope`", "required", "The account, a site or a list of sites. Ask if missing."], ["`max_devices`", "50", "Hardware audits read per run, online devices first. Devices past the cap are listed as \"audit not read\" and Coverage says how many."], ["`readiness_results`", "none", "Windows 11 readiness results the user pastes (from the console, a report or a Run Quick Job result), used instead of guessing. The connector cannot read earlier results itself."], ["`timezone`", "the user's", "The connector has no account timezone. UTC if unknown, and say so."], ["`html`", "off", "On when the message contains the word `html`."]],
    tools=[["Filter IDs", "`list_device_filters` `filter_type: \"default\"`", "Resolve `MS Win 10` and `MS Win 11` **by name** (ids 22 and 109 on the test tenant; ids can differ per account)."], ["Devices", "`list_devices` with exactly one of `filter_id`, `site_uid`", "Account scope: `filter_id` of `MS Win 10`. Site scope: `site_uid`, keep the Windows 10 rows by OS name (`filter_id` plus `site_uid` is refused). Fields: `hostname`, `operatingSystem`, `online`, `lastSeen` (ms), `siteUid`, `device_uid`, `device_type`. `max` 1 to 250, use 50; page with `nextCursor`, same query and `max`."], ["Windows 11 count", "`list_devices` `filter_id` of `MS Win 11`, `max: 1`", "Context only: read `total`, not the rows."], ["Hardware", "`get_device_audit`", "`systemInfo.totalPhysicalMemory`, `systemInfo.totalCpuCores`, `logicalDisks` (`diskIdentifier` C:, `size`), `processors[].name`, `systemInfo.manufacturer` and `model`. No OS section, TPM, Secure Boot or processor generation, even though `_enhanced.sections_available` lists `operating_system`. A VMware audit is about 10 KB because it lists some 60 empty memory slots."]],
    gather=["**Resolve the scope** and echo it in one line.", "**Resolve the filters** `MS Win 10` and `MS Win 11` by name.", "**Find Windows 10 devices.** Account: page `list_devices` with the `MS Win 10` filter and keep the filter's `total` as `matched`. Site: page the site's devices and keep rows whose OS name says Windows 10. `Windows Server` is never Windows 10: decide by the OS name, never by build or `device_type`.", "**Count Windows 11** with one `list_devices` call on the `MS Win 11` filter, `max: 1`, and keep `total`. Account scope only.", "**Read the hardware audit** for each Windows 10 device, online first, then offline, up to `max_devices`. Pass the audit object to the script as it came; do not pick fields by hand.", "**Add readiness results** only when the user supplies them. Do not look for earlier results in activity logs: the connector cannot open them (see known gaps).", "**Run the script:** `python3 scripts/win10_exit.py` with `params.now_ms` (now, UTC), `matched`, `windows_11` and one row per device: `device_uid`, `hostname`, site name, `operatingSystem`, `online`, `lastSeen`, `device_type`, `audit` (or null), `readiness`. Use its verdict, counts and order as written."],
    rules=["**Never runs anything.** No readiness check and no upgrade from this Skill. Running the account's readiness Component is a plain-words suggestion for the technician, done in `drmm-run-quick-job`, one device per run.", "**Do not guess readiness.** TPM, Secure Boot and CPU support are not in the device record. Without a readiness result a device is \"readiness not known\", never \"ready\".", "**The processor hint is a hint.** It comes from the processor name only, is shown as \"likely supported\", \"likely not supported\" or \"unknown\", and never makes a device ready or blocked.", "**Extended security updates are not visible.** Say \"ESU status not visible\" once, and do not tell the customer they are covered or not covered.", "**Hardware data comes from the audit** and can be up to 24 hours old.", "**Check-in age is not offline.** `lastSeen` can be days old on a device that is online. Show the age, label an online device over 24 hours \"check-in stale\", and keep it in the online list.", "**Never use `device_type`** for anything but display. It is chassis text."],
    reasoning=["**Blocked** means the audit shows less than 4 GB memory, fewer than 2 cores or a C: disk under 64 GB, or a readiness result says blocked. These are the Windows 11 minimums for memory, cores and storage only. The script allows 10 percent slack, so a 4 GB machine that reports a little under 4 GiB is not blocked.", "**Not known** is a device with no blocker in the audit and no readiness result. It may still fail on TPM, Secure Boot or CPU. A device whose audit was not read is also not known, with that reason.", "**Processor hint** (from the name, set by the script): Intel Core 8th generation or later, Core Ultra and AMD Ryzen 3000 or later are \"likely supported\"; Intel Core 6th generation or earlier, Core 2 and Ryzen 1000 are \"likely not supported\"; everything else is \"unknown\", including Xeon, Celeron, Pentium, Intel 7th generation and Ryzen 2000. A virtual machine reports the host's processor and also needs a virtual TPM: the script adds that note.", "**LTSC editions** have their own support end date. The script notes them; send dates to `drmm-os-lifecycle`.", "**Order of moves** (set by the script): ready first, then not known (likely supported, unknown, likely not supported), then blocked, by site. Blocked devices are replacement candidates, not upgrade candidates.", "Offline devices are last-known and ordered the same way.", "**Verdict** comes from the script: 🟢 none left; 🔴 an online device is blocked; 🟠 otherwise. When every Windows 10 device is offline the verdict is 🟠 \"all offline, last-known data only\": never 🟢, and nothing is offered to move now."],
    output="""```markdown
# Windows 10 Exit Planner: [scope]
**[date time tz]** · [n Windows 10 read of n matched] · [n online] · [n offline] · [n Windows 11 for context] · audits up to 24 hours old

## [🔴|🟠|🟢] [Verdict from the script: n Windows 10 devices remain, n ready, n blocked, n need a readiness check]
[One or two sentences, numbers in **bold**.]

## Order of moves (online)
| # | Device | Site | State | Processor hint | Why | Last check-in |
|---|---|---|---|---|---|---|

## By site
| Site | Ready | Not known | Blocked | Offline | Total |
|---|---|---|---|---|---|

## What blocks the move
| Blocker | Devices |
|---|---|

## Last known (offline)
| Device | Site | State | Processor hint | Last reported |
|---|---|---|---|---|

## Next steps
[Plain words: run the account's Windows 11 readiness Component on the "not known" devices through `drmm-run-quick-job`, one device per run, then paste the results here; plan replacement for blocked ones; bring offline devices back online or retire them.]

---
**Coverage:** Windows 10 Exit Planner v0.2.0 (alpha) · [n of n] Windows 10 devices read · [n of n] hardware audits read · [n online with check-in stale] · TPM, Secure Boot and prior readiness results not readable through the connector · processor support from the name only · ESU status not visible · memory, cores and storage minimums only · [non-default parameters]
```

Rules: workstations only (servers are out of scope: say so); no IP or MAC addresses (the audit carries MACs); show `lastSeen` age, never "offline" from it; every number from the script. When `html` is on, deliver the same content as a styled page.""",
    handoffs=["End-of-support dates for every OS, servers and LTSC included → `drmm-os-lifecycle`.", "Refresh budgets → `drmm-computer-lifecycle-planning`.", "One device in detail → `drmm-device-quick-look`.", "Stale or dead records → `drmm-stale-and-ghost-devices`.", "Run a readiness check or an upgrade on one device → `drmm-run-quick-job` (the technician starts it; this Skill does not)."],
    quit_before="**Empty scope.** When the scope has no Windows 10 devices, run the script once with no devices and report the script's verdict (none left). Say how many devices the scope had and, at account scope, the Windows 11 count. If the scope itself has 0 devices, say it appears empty and give no verdict colour.",
    quit="the connector cannot be reached; the scope cannot be resolved; the `MS Win 10` filter cannot be found at account scope (then ask for sites); a tool returns `rate_limited` (stop, report what was read, do not retry); or a tool times out twice on the same call (then report what was read).",
    changelog="Read-only exit plan: Windows 10 devices, audit-based blockers, order of moves.",
    changelog_newer=["0.2.0 (9 Dec 2026) — Promoted from backlog to Q4 2026 and tested on a live tenant. Stays read only: the planned upgrade run is dropped; readiness checks and upgrades are a plain-words suggestion for `drmm-run-quick-job`. Uses the `MS Win 10` and `MS Win 11` default filters by name. The script reads the raw audit (memory, cores, C: disk, processor name), adds a cautious processor hint, notes virtual machines and LTSC editions, passes `lastSeen` through with a check-in-stale flag, gives its own verdict (including all-offline) and reports audits read against devices matched. Known gaps now say that earlier readiness results cannot be read through the connector."],
    does="Lists the Windows 10 devices still in your scope, what blocks each from Windows 11 as far as the data shows, a cautious processor hint, and the order to move them.",
    never=["Run a readiness check or an upgrade", "Call a device ready without a readiness result", "Call a processor supported or unsupported as fact: it gives a hint from the name", "Say whether extended security updates are in place"],
    ask=["`drmm-windows-10-exit-planner \"Northwind Legal\"`", "`drmm-windows-10-exit-planner \"the whole account\"`", "`drmm-windows-10-exit-planner \"the whole account\"` and paste readiness results you already have", "Add `html` for a styled page."],
    readme_extra="## About the data\n\nThe device record and the hardware audit have no TPM, Secure Boot, processor-support or extended-update information, and no operating-system section. The processor name gives a cautious hint only. The connector cannot read an earlier Windows 11 readiness result: paste it if you have it. Without one, a device is \"readiness not known\". Hardware comes from the audit, up to 24 hours old.\n\n",
    gaps=[
        "**Earlier readiness results cannot be read.** The account's readiness Component (\"Windows 11 Readiness Check [WIN]\" on the test tenant) writes to job output and optionally a UDF. The connector shows no UDFs on devices. Activity-log job rows carry a numeric `job.id`, not the job UID `get_job_status` needs (tried 9 Dec: 404), their summary is cut before the Component name, and no tool returns their output. So the Skill uses only results the user pastes.",
        "**No TPM, Secure Boot or processor generation.** `get_device_audit` has only the processor name and no OS section, although `_enhanced.sections_available` lists `operating_system`.",
        "**The processor hint is a name match.** It covers Intel Core and AMD Ryzen naming; Xeon, Celeron, Pentium, Athlon, ARM, Intel 7th generation and Ryzen 2000 stay \"unknown\". A virtual machine shows the host's processor.",
        "**ESU enrolment is not visible** to the connector.",
        "**Only memory, cores and storage minimums** are checked from the audit, and the system disk is taken to be C:.",
        "**Offline devices are last-known.** On the test tenant 28 of 30 Windows 10 devices were offline; the plan then rests on old audits.",
        "**Servers are out of scope.** Windows Server lifecycle is in `drmm-os-lifecycle`.",
        "**Audit size.** A VMware desktop audit is about 10 KB (some 60 empty memory slots), so `max_devices` defaults to 50.",
    ],
    example="""```
Windows 10 Exit Planner v0.2.0 · last updated 9 Dec 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the Windows 10 devices and their hardware audits for Northwind Legal. Expect a minute. This Skill only reads.
Tip: say "drmm-windows-10-exit-planner readme" for the full guide and all parameters.
```

# Windows 10 Exit Planner: Northwind Legal
**9 Dec 2026 17:30 UTC** · 4 of 4 Windows 10 devices read · 3 online · 1 offline · audits up to 24 hours old

## 🔴 Four Windows 10 devices remain: one online is blocked, two need a readiness check
**NWL-WS09** has less than 4 GB memory. No device is ready: no readiness results were supplied.

## Order of moves (online)
| # | Device | Site | State | Processor hint | Why | Last check-in |
|---|---|---|---|---|---|---|
| 1 | NWL-WS03 | Northwind Legal | Not known | Likely supported (Intel Core 10th generation) | TPM, Secure Boot and CPU support are not in the device record | 1 hour ago |
| 2 | NWL-WS05 | Northwind Legal | Not known | Unknown (Xeon) | Virtual machine: needs a virtual TPM | 2 days ago (check-in stale) |
| 3 | NWL-WS09 | Northwind Legal | Blocked | Likely not supported (Intel Core 6th generation) | Less than 4 GB memory | 1 hour ago |

## Next steps
Run the account's Windows 11 readiness Component on NWL-WS03 and NWL-WS05 through Run Quick Job, one device per run, and paste the results here. Plan a replacement for NWL-WS09.

---
**Coverage:** Windows 10 Exit Planner v0.2.0 (alpha) · 4 of 4 Windows 10 devices read · 4 of 4 hardware audits read · 1 online with check-in stale · TPM, Secure Boot and prior readiness results not readable through the connector · processor support from the name only · ESU status not visible""",
)
