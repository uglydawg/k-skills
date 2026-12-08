SPEC = dict(
    name="drmm-edr-and-defender-health", quarter="backlog",
    title="EDR and Defender Health",
    acts=True,
    script="av_health.py",
    execution="read and act — every action needs the user's explicit yes",
    question="Protection is installed. Is it working?",
    desc=("Finds devices in a Datto RMM account, a site or one device where antivirus or EDR is present but not healthy - not running, running but out of date, tamper protection off, definitions stale, scan overdue - and, for Microsoft Defender and Datto EDR, proposes the account's matching maintenance Component for one device at a time, only after the user's explicit yes to an exact preview. "
          "Opens with a start-up note (version, expected wait). Reads the antivirus product and status Datto RMM records, the account's EDR software filter and open alerts from the Defender and EDR monitors, and ranks servers first with a bundled script. Other products are reported only. "
          "Use this whenever the user asks whether antivirus or Defender is working, out of date or switched off, tamper protection, Defender definitions, EDR agent health, or to fix unhealthy protection on a device. For which devices have no protection or no EDR at all, use drmm-security-coverage-gaps."),
    starting="reading antivirus records, the EDR filter and Defender/EDR monitor alerts for [scope]. Expect [a minute | a few minutes]. Nothing runs on any device unless you approve it.",
    params=[
        ["`scope`", "required", "One device, a site, a list of sites, or the account. Ask if missing."],
        ["`history_days`", "7", "Window for the Defender and EDR monitor alerts."],
        ["`max_devices`", "100", "Device records read per page; above this the Skill pages and says what was left out."],
        ["`timezone`", "the user's", "UTC if unknown, and say so."],
        ["`html`", "off", "On when the message contains the word `html`."],
    ],
    tools=[
        ["Devices", "`list_devices` (`site_uid`), `get_device`", "Antivirus product and status, online, type. `antivirus: {}` means no data reported, never no antivirus. Max 100."],
        ["Filters", "`list_default_filters`, `list_custom_filters`", "The account's EDR or MDR software filter shows which devices carry an EDR agent. Resolve by name."],
        ["Alerts", "`list_alerts` (open, then resolved max 50 per device)", "Alerts from the Defender tamper-protection, Defender update and scan monitors. Use the alert `timestamp`."],
        ["Components", "`list_components` (50 per page)", "Find the maintenance Components by name; read `variables`."],
        ["Run, poll", "`create_job`, `get_job_status`", "Only through the Quick Job path."],
    ],
    gather=[
        "**Resolve the scope.** One device, a site, or the account (list sites first). Page devices at 100 or fewer.",
        "**Per device keep:** hostname, site, type (server or workstation: from the filters or the OS name, never from the chassis type), `online`, antivirus product and status (null when the record is empty), and EDR presence from the account's EDR filter.",
        "**Alerts.** Read open alerts, and resolved alerts within `history_days`, from the Defender tamper, Defender update and scan monitors and from the EDR monitors. Pass the monitor name and diagnostics text to the script.",
        "**Run the script:** `python3 scripts/av_health.py`. Use its output as written.",
    ],
    rules=[
        "**An empty antivirus record is \"no data\", never \"no antivirus\".** Report those devices in their own count and send the question to `drmm-security-coverage-gaps`.",
        "**First cut: Microsoft Defender and Datto EDR.** These two get a remediation proposal. Every other product is reported with its raw product name and status and a plain-words note to check it in its own console.",
        "**Touching security tools is a large-impact step.** Every preview opens with a bold warning that the device's protection is being changed. Never disable or uninstall protection. The Skill proposes only maintenance and reset Components that restore it.",
        "**Impact comes from the Component's own description.** The Skill's notes do not cover these Components, so state what the description says and label it \"impact from the component's description\". If the description is empty or unclear, say so and offer the step only when the name says it checks or maintains.",
    ],
    reasoning=[
        "**Unhealthy** means status `NotRunning` or `RunningAndNotUpToDate`, or an open alert from a Defender or EDR monitor (tamper off, definitions stale, scan overdue). `NotDetected` is a coverage gap, not a health finding: it is listed and handed to `drmm-security-coverage-gaps`.",
        "Tiers (set by the script): 1 a server whose protection is not running or not detected; 2 a server running but out of date or with a monitor alert; 3 a workstation not running or not detected; 4 other workstations.",
        "The device record has no definition date, no tamper-protection flag and no scan time. Those come only from the monitor alerts. If no monitor is deployed the Skill says it cannot see them, instead of calling the device healthy.",
        "A healthy count means status running and up to date and no open monitor alert. It is not a security guarantee.",
    ],
    act="""## Fix (one device, after the user picks)

The user picks a row ("fix 1"). Then follow the Quick Job path.

- **Microsoft Defender:** the account's Windows Defender Maintenance Component. **Datto EDR:** Datto EDR Maintenance, or Datto EDR Reset Defender Management when the alerts show Defender management by the EDR is broken. Use the account's names, UIDs and variables.
- The preview opens with the bold warning: **this changes the protection on [hostname].** Name the logged-on user for a workstation, and require the hostname typed for a server.
- Run, poll, read stdout and stderr. "Success" with an error in stderr is "ran, no result".
- **Verify** by reading the device record and the monitor alerts again. The antivirus status comes from the audit and can take up to 24 hours to change; a manual Run audit on the device in the console refreshes it at once. State when the record was read. Never say "healthy" on the job's success alone.

**Stop** after the first failed step.
""",
    output="""```markdown
# EDR and Defender Health: [scope]
**[date time tz]** · [n devices read] · [n online] · [window] · Coverage below

## [🔴|🟠|🟢] [Verdict: n servers and n workstations have protection that is not healthy]
[One or two sentences, numbers in **bold**.]

## Not healthy (online)
| # | Device | Site | Type | Product | Status | Why it ranks here | Next |
|---|---|---|---|---|---|---|---|

## By product
| Product family | Devices not healthy |
|---|---|

## Last known (offline)
| Device | Site | Product | Status |
|---|---|---|---|

## No data and coverage gaps
[Count of devices with no antivirus data, and devices with no protection detected, handed to drmm-security-coverage-gaps.]

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|

**To start:** reply "fix 1". I will show exactly what will run on [hostname] and wait for your yes.

## Jobs run
[Table from the Quick Job path, or "None".]

---
**Coverage:** EDR and Defender Health v0.1.0 (alpha) · [devices read] · monitors seen: [names or "none deployed"] · definitions, tamper and scan state only from monitor alerts · first cut: Microsoft Defender and Datto EDR · [gaps] · [non-default parameters]
```

Rules: servers first; raw product names exactly as reported, misspellings included; no IP or MAC addresses. When `html` is on, deliver the same content as a styled page.""",
    handoffs=[
        "No protection or no EDR at all → `drmm-security-coverage-gaps`.",
        "One device is generally unwell → `drmm-device-quick-look` or `drmm-device-troubleshooter`.",
        "Alerts from these monitors keep firing → `drmm-alert-noise-review`.",
        "Which devices run which security software → `drmm-software-finder`.",
    ],
    quit="the connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call; the device goes offline before a step; a job fails; the user says no or does not answer; or the needed maintenance Component is missing from the account.",
    changelog="Health ranking for Microsoft Defender and Datto EDR, maintenance Components through the Quick Job path.",
    does=("Finds devices where antivirus or EDR is present but not working, and for Microsoft Defender and Datto EDR proposes the maintenance step, one device at a time, only after your yes.\n\n"
          "1. **Read.** Antivirus product and status, the EDR filter and alerts from the Defender and EDR monitors.\n2. **Rank.** A script puts servers first, and not running before out of date.\n3. **Fix.** You pick a device. The Skill previews the account's maintenance Component and waits for your yes."),
    never=["Disable or remove protection", "Call an empty antivirus record \"no antivirus\"", "Fix products outside the first cut: they are reported only"],
    ask=["`drmm-edr-and-defender-health \"Northwind Legal\"`", "`drmm-edr-and-defender-health \"all servers\"`", "`drmm-edr-and-defender-health \"NWL-SRV02\"`", "Add `html` for a styled page."],
    readme_extra="## About the data\n\nThe device record shows product and status only. Tamper protection, definition age and scan state are seen only when the account runs the matching monitors; otherwise the report says it cannot see them.\n\n## Approving a step\n\nThese steps change the protection on a device. The preview says so in bold. For a server you type the hostname.\n\n",
    gaps=[
        "**Health is read from status and monitor alerts.** The device record has no definition date, tamper flag or scan time. Open question from the scope: how an unhealthy state is read for each product without running something. Answer for 0.1.0: status plus monitor alerts, and \"cannot see\" when no monitor exists.",
        "**First cut is two products.** Microsoft Defender and Datto EDR. Open question: which products come next.",
        "**Component effects are not in the Skill's notes.** The Skill states the Component's own description and labels it so. Names and variables differ per account.",
        "**EDR presence needs the account's EDR filter.** Without one the Skill cannot tell which devices carry an EDR agent.",
        "**Empty antivirus records are common** and can change between runs; they are counted as no data.",
    ],
    example="""```
EDR and Defender Health v0.1.0 · last updated 29 Oct 2026 · reads first, acts only after your yes · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading antivirus records, the EDR filter and Defender/EDR monitor alerts for Northwind Legal. Expect a minute. Nothing runs on any device unless you approve it.
Tip: say "drmm-edr-and-defender-health readme" for the full guide and all parameters.
```

# EDR and Defender Health: Northwind Legal
**29 Oct 2026 15:30 UTC** · 9 devices read · 8 online · 7 days of alerts

## 🔴 One server has protection that is not running, two workstations are out of date
**NWL-SRV02** reports Windows Defender as **not running**.

## Not healthy (online)
| # | Device | Site | Type | Product | Status | Why it ranks here | Next |
|---|---|---|---|---|---|---|---|
| 1 | NWL-SRV02 | Northwind Legal | Server | Windows Defender | NotRunning | Protection is not running | Maintenance Component |
| 2 | NWL-WS03 | Northwind Legal | Workstation | Mcafeee Total Protection | RunningAndNotUpToDate | Running but not up to date | Report only |

## No data and coverage gaps
1 device reports no antivirus data. Ask drmm-security-coverage-gaps.

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Run Defender maintenance on NWL-SRV02 | Fix | Windows Defender Maintenance — in your account | Your yes, hostname typed |

---
**Coverage:** EDR and Defender Health v0.1.0 (alpha) · 9 of 9 devices read · monitors seen: Defender tamper protection · definitions and scan state only from monitor alerts · first cut: Microsoft Defender and Datto EDR""",
)
