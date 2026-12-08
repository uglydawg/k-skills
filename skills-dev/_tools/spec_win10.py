SPEC = dict(
    name="drmm-windows-10-exit-planner", quarter="backlog", title="Windows 10 Exit Planner", acts=False, script="win10_exit.py",
    execution="read only in 0.1.0; the gated upgrade run follows in 0.2.0",
    question="Which devices still run Windows 10, which can move to Windows 11, which are blocked and why, and in what order?",
    desc=("Read-only plan for the Windows 10 devices still in a Datto RMM account or chosen sites, now that Windows 10 support has ended. Opens with a start-up note (version, expected wait). Lists each Windows 10 workstation with what blocks the move to Windows 11 from the hardware audit (memory, cores, system disk) and, where the account has run it, the Windows 11 readiness result, groups them by site, orders the moves (ready first, unknown next, blocked last) and says what the connector cannot see, including extended security update enrolment, TPM and Secure Boot, with a bundled script doing the counting. "
          "Servers are left to the OS lifecycle Skill. Use this whenever the user asks which devices still run Windows 10, which can upgrade to Windows 11, what blocks an upgrade, or to plan the Windows 10 exit for a customer. For the end-of-support dates of every OS, use drmm-os-lifecycle."),
    starting="reading operating systems and hardware audits for [scope]. Expect [a minute | several minutes]. This version only reads.",
    params=[["`scope`", "required", "The account, a site or a list of sites. Ask if missing."], ["`max_devices`", "150", "Hardware audits read per run. Above this, read OS from the device list first and ask for sites."], ["`readiness_results`", "none", "Windows 11 readiness results the user already has for devices (pasted or from the account), used instead of guessing."], ["`timezone`", "the user's", "UTC if unknown, and say so."], ["`html`", "off", "On when the message contains the word `html`."]],
    tools=[["Devices", "`list_devices` (`site_uid`)", "OS name and build, online, type, site. Max 100 per page. Windows 10 is read from the OS name."], ["Hardware", "`get_device_audit`", "Memory, cores, system disk size. One call per Windows 10 device within the budget."], ["Filters", "`list_default_filters`, `list_custom_filters`", "A Windows 10 filter, if the account has one, narrows the account scope."]],
    gather=["**Resolve the scope** and echo it in one line.", "**Find Windows 10 devices** from the OS name in the device list (or the account's Windows 10 filter). `Windows Server` is never Windows 10: decide by the name, never by build alone.", "**Read the hardware audit** for each online Windows 10 device within `max_devices`. Devices not read are counted as \"not read\".", "**Add readiness results** only if the user supplied them or the account already holds them. Never run a readiness Component in this version.", "**Run the script:** `python3 scripts/win10_exit.py`. Use its output as written."],
    rules=["**Read only in 0.1.0.** No Component runs. The upgrade run is version 0.2.0 and will go through the Quick Job path, one device per run.", "**Do not guess readiness.** TPM, Secure Boot and CPU support are not in the device record. Without a readiness result a device is \"readiness not known\", never \"ready\".", "**Extended security updates are not visible.** Say \"ESU status not visible\" once, and do not tell the customer they are covered or not covered.", "**Hardware data comes from the audit** and can be up to 24 hours old."],
    reasoning=["**Blocked** means the audit shows less than 4 GB memory, fewer than 2 cores or a system disk under 64 GB, or a readiness result says blocked. These are the Windows 11 minimums for memory, cores and storage only.", "**Not known** is a device with no blocker in the audit and no readiness result. It may still fail on TPM, Secure Boot or CPU.", "**Order of moves** (set by the script): ready first, then not known, then blocked, by site. Blocked devices are replacement candidates, not upgrade candidates.", "Offline devices are last-known and ordered the same way."],
    output="""```markdown
# Windows 10 Exit Planner: [scope]
**[date time tz]** · [n devices read] · [n Windows 10] · audits up to 24 hours old · Coverage below

## [🔴|🟠|🟢] [Verdict: n Windows 10 devices remain, n are ready, n are blocked, n need a readiness check]
[One or two sentences, numbers in **bold**.]

## Order of moves (online)
| # | Device | Site | State | Why |
|---|---|---|---|---|

## By site
| Site | Ready | Not known | Blocked | Total |
|---|---|---|---|---|

## What blocks the move
| Blocker | Devices |
|---|---|

## Last known (offline)
| Device | Site | State |
|---|---|---|

## Next steps
[Plain words: run the readiness check on the "not known" devices, plan replacement for blocked ones. The upgrade run is not part of this version.]

---
**Coverage:** Windows 10 Exit Planner v0.1.0 (alpha) · [hardware audits read of devices in scope] · TPM, Secure Boot and CPU support not in the record · ESU status not visible · memory, cores and storage minimums only · [non-default parameters]
```

Rules: workstations before nothing else in this Skill (servers are out of scope: say so); no IP or MAC addresses. When `html` is on, deliver the same content as a styled page.""",
    handoffs=["End-of-support dates for every OS, servers included → `drmm-os-lifecycle`.", "Refresh budgets → `drmm-computer-lifecycle-planning`.", "One device in detail → `drmm-device-quick-look`.", "Stale or dead records → `drmm-stale-and-ghost-devices`."],
    quit="the connector cannot be reached; the scope cannot be resolved; or a tool times out twice on the same call (then report what was read).",
    changelog="Read-only exit plan: Windows 10 devices, audit-based blockers, order of moves. The gated upgrade run is planned for 0.2.0.",
    does="Lists the Windows 10 devices still in your scope, what blocks each from Windows 11 as far as the data shows, and the order to move them.",
    never=["Run a readiness check or an upgrade (not in this version)", "Call a device ready without a readiness result", "Say whether extended security updates are in place"],
    ask=["`drmm-windows-10-exit-planner \"Northwind Legal\"`", "`drmm-windows-10-exit-planner \"the whole account\"`", "Add `html` for a styled page."],
    readme_extra="## About the data\n\nThe device record has no TPM, Secure Boot or processor-support information, and no extended-update enrolment. The report says so and treats those devices as \"readiness not known\". Hardware comes from the audit, up to 24 hours old.\n\n",
    gaps=["**Readiness is mostly unknown.** The readiness result lives in a UDF or job output, not the device record. Version 0.2.0 will run the readiness Component per device through the Quick Job path.", "**ESU enrolment is not visible** to the connector.", "**Only memory, cores and storage minimums** are checked from the audit.", "**Open questions:** whether the account has a Windows 10 filter, and which readiness source to trust when the audit and the Component disagree.", "**Servers are out of scope.** Windows Server lifecycle is in `drmm-os-lifecycle`.", "**Version 0.2.0** adds the gated upgrade run; the Skill's execution field changes with it."],
    example="""```
Windows 10 Exit Planner v0.1.0 · last updated 29 Oct 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading operating systems and hardware audits for Northwind Legal. Expect a minute. This version only reads.
Tip: say "drmm-windows-10-exit-planner readme" for the full guide and all parameters.
```

# Windows 10 Exit Planner: Northwind Legal
**29 Oct 2026 17:30 UTC** · 9 devices read · 4 Windows 10 · audits up to 24 hours old

## 🟠 Four Windows 10 devices remain: one is blocked, three need a readiness check
## Order of moves (online)
| # | Device | Site | State | Why |
|---|---|---|---|---|
| 1 | NWL-WS03 | Northwind Legal | Not known | TPM, Secure Boot and CPU support are not in the device record |
| 2 | NWL-WS09 | Northwind Legal | Blocked | Less than 4 GB memory |

---
**Coverage:** Windows 10 Exit Planner v0.1.0 (alpha) · 4 of 4 hardware audits read · TPM, Secure Boot and CPU support not in the record · ESU status not visible""",
)
