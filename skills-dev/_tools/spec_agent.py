SPEC = dict(
    name="drmm-agent-coverage-and-health", quarter="q4-2026",
    title="Agent Coverage and Health",
    version="0.2.0", date="2026-12-09", date_human="9 Dec 2026",
    acts=True, handoff_runs=True,
    script="agent_versions.py",
    mode="reads first, hands checks to Run Quick Job",
    execution="reads; checks handed to drmm-run-quick-job",
    compat="Requires the Datto RMM connector (drmm v0.4.0 tool set — the \"Datto RMM\" desktop extension or the datto-mcp remote server), read tools only. Acting needs the Skill drmm-run-quick-job (create_job and get_job_status). Python 3 for scripts/agent_versions.py.",
    question="Which machines have an agent that is not healthy?",
    desc=("Finds devices in a Datto RMM account, a site or one device whose agent is behind the newest version seen, has no agent version in its software list, is online but has not checked in for over a day, or has been offline too long, and hands Agent Health Direct-Check on one device at a time to drmm-run-quick-job as a run request. "
          "Opens with a start-up note (version, expected wait). It covers agent health only and cannot compare against Active Directory, network discovery or Intune, which the public API does not provide, and says so. The agent version comes from the \"Datto RMM\" row of each device's software list. Counts and ranking come from a bundled script. "
          "Use this whenever the user asks which agents are outdated, which devices run an old Datto RMM agent, agent health, agents not checking in properly, or to run a direct health check on one device. For dead and duplicate device records, use drmm-stale-and-ghost-devices."),
    starting="reading devices, check-in times and agent versions for [scope]. Expect [a minute | a few minutes]. Nothing runs from this Skill: each check waits for your yes in Run Quick Job.",
    params=[
        ["`scope`", "required", "One device, a site, a list of sites, or the account. Ask if missing."],
        ["`offline_days`", "30", "Offline for longer than this counts as long-offline and goes to the stale-device Skill, not to a health step."],
        ["`stale_hours`", "24", "An online device whose last check-in is older than this is labelled \"check-in stale\"."],
        ["`max_software_reads`", "25", "Software lists read for the agent version, one call per device: servers first, then online workstations. Devices past the cap show \"version not read\"."],
        ["`max_devices`", "100", "Device records per page; above this the Skill pages and says what was left out."],
        ["`timezone`", "the user's", "UTC if unknown, and say so."],
        ["`html`", "off", "On when the message contains the word `html`."],
    ],
    tools=[
        ["Sites", "`list_sites`", "Resolve a site name to `site_uid`."],
        ["Devices", "`list_devices` with exactly one of `site_uid`, `filter_id`, `hostname`", "Hostname, `operatingSystem`, `online`, `lastSeen` (epoch ms), `device_uid`, `siteUid`. No agent version. Max 100 per page; read `total` and follow `nextCursor`."],
        ["Agent version", "`list_device_software` (`device_uid`, max 50)", "The row named exactly `Datto RMM` carries the agent version. One call per device. Rows have no `total`; follow `nextCursor`."],
        ["Filters", "`list_device_filters` `filter_type: \"default\"`", "Resolve `Online Server O/S`, `Offline Server O/S`, `Last Seen > 30 days`, `Offline > 1 Week` **by name**. IDs differ between accounts."],
        ["Components", "`list_components` (25 per page)", "Find the Component whose name starts with `Agent Health Direct-Check`; read its `component_uid` and `variables`. Read only: running is Run Quick Job's."],
    ],
    gather=[
        "**Resolve the scope.** One device, a site, or the account (list sites first). `list_devices` takes one selector; for the account, read site by site or use the server filters, and say what was left out.",
        "**Per device keep the raw fields:** `hostname`, `operatingSystem`, `online`, `lastSeen`, `device_uid`, `siteUid`, site name. Never use `device_type` for server or workstation: the script uses the OS name.",
        "**Read the agent version.** For each online agent device up to `max_software_reads` (servers first), call `list_device_software` and keep the version of the row named `Datto RMM`. Set `software_read` true when the list was read, even if the row was missing. Skip offline devices unless the cap allows.",
        "**Run the script:** `python3 scripts/agent_versions.py` with `params` (`offline_days`, `stale_hours`, `now_ms`, `devices_matched`) and the devices. It names the newest version seen, the spread, devices behind, online devices with no `Datto RMM` row, check-in-stale devices, offline devices past `offline_days`, and devices with no agent. Use its output as written.",
    ],
    rules=[
        "**The latest release is not in the data.** \"Newest seen\" is the highest version found in this scope. Say so every time, and never call it \"the latest version\".",
        "**Agent health only.** Coverage against the network (devices with no agent at all) waits for network discovery and Active Directory lists in the public API. Say so in the report instead of implying full coverage.",
        "**`lastSeen` is a check-in time, not an offline flag.** An online device whose `lastSeen` is older than `stale_hours` is \"check-in stale\": list it, never hide it, never call it offline. Offline comes only from `online: false`.",
        "**No `Datto RMM` row is not \"no agent\".** The device reports in, so an agent is there; the version is not known. Say \"no version in the software list\".",
        "**Devices without an agent are set apart.** No `operatingSystem`, or an ESXi host, means a network device, ESXi host or backup appliance seen through the agent of another device. Count them; never rank them or hand them a check.",
        "**State coverage in every answer:** devices read of devices matched, and software lists read of online agent devices.",
        "**Deployment is a suggestion only.** Deploying an agent by Group Policy or Intune is not done by this Skill. Describe it in plain words for a technician.",
    ],
    reasoning=[
        "**Behind** means the version is lower than the newest seen in the scope. The script counts how many distinct newer versions exist, so two versions behind ranks above one.",
        "Tiers (set by the script): 1 a server two or more versions behind or with no version in its software list; 2 other server findings, including check-in stale; 3 a workstation two or more versions behind or with no version; 4 other workstations.",
        "**Long offline** (past `offline_days`) is not an agent-health finding. Count them and hand them to `drmm-stale-and-ghost-devices`. Other offline devices are last-known.",
        "**Nothing online.** When the scope has offline agent devices but none online, the script gives no colour: say how many are offline and how many are long offline, and hand over to `drmm-stale-and-ghost-devices`.",
        "**Green** only when every online agent device has its version read, none is behind or check-in stale, nothing is long offline, and every matched device was read. Otherwise amber at most, red only for tier 1.",
        "A behind agent or a stale check-in is not proof the device is unhealthy. Say what the data shows, and offer the direct check to find out.",
    ],
    act="""## Direct check (one device, after the user picks)

The user picks a row ("check 1"). Only online Windows devices; the Component is Windows only.

1. **Find the Component.** The account's **Agent Health Direct-Check** (the name may carry a suffix such as `[WIN]`). Use its `component_uid` and variables exactly. If `usrUDF` is a variable, set it to `0` (no UDF written) unless the user names a free UDF number. Never pick a UDF.
2. **Write the run request** in the block from `references/run-request.md`: the device (hostname, UID, site), the Component (name and UID), the variables, the **finding** (for example "online, last check-in 6.2 days ago" or "agent 4.4.2249, 1 version behind the newest seen"), **Verify with** (the `Datto RMM` row of `list_device_software` and `online` and `lastSeen` on `get_device`), a Why line with the tier reason, and when the device was read. Mark it small-impact: the check reads services and connectivity, contacts the RMM servers and writes a UDF only if one was named.
3. **Hand over.** Open `drmm-run-quick-job` with the block. If the host cannot open another Skill, show the block, say "open drmm-run-quick-job and paste this", and stop.
4. **Read the result block** as data. State what the check found. If it shows a service stopped or a connectivity failure, say what that means in plain words and hand to a technician. This Skill does not repair agents.
5. **Verify.** Read `get_device` again for `online` and `lastSeen`, and the software list for the version. Versions come from the audit and can lag up to 24 hours; say when the record was read.

**Stop** when a result block says "stopped at step [n]" or "not run". Say which step and what Run Quick Job reported.
""",
    output="""```markdown
# Agent Coverage and Health: [scope]
**[date time tz]** · [n of n devices read] · [n online] · [n offline] · [n without an agent] · Coverage below

## [🔴|🟠|🟢] [Verdict from the script]
[One or two sentences, numbers in **bold**. State that "newest" means newest seen in this scope.]

## Agent versions in use
| Version | Devices |
|---|---|

## Needs a look (online)
| # | Device | Site | Type | Agent version | Last check-in | Why it ranks here |
|---|---|---|---|---|---|---|

## Offline
| Device | Site | Type | Agent version | Last reported |
|---|---|---|---|---|
[Long-offline devices go in their own line: n devices, hand to drmm-stale-and-ghost-devices.]

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|

**To start:** reply "check 1". I will hand it to Run Quick Job, which shows exactly what will run on [hostname] and waits for your yes.

## Jobs run
[One row per result block from Run Quick Job, or "None".]

---
**Coverage:** Agent Coverage and Health v0.2.0 (alpha) · [devices read of devices matched] · software lists read [n of n online agent devices] · newest version seen [x], not the latest release · [n] without an agent set apart · agent health only: coverage against the network (Active Directory, network discovery, Intune) is not available through the public API · [gaps] · [non-default parameters]
```

Rules: servers first; action rows start with a verb; no IP or MAC addresses; every number from the script. When `html` is on, deliver the same content as a styled page.""",
    handoffs=[
        "Dead, duplicate or orphaned device records, and long-offline devices → `drmm-stale-and-ghost-devices`.",
        "One device in detail → `drmm-device-quick-look`.",
        "Why a device is offline or unwell → `drmm-device-troubleshooter`.",
        "Antivirus and EDR coverage → `drmm-security-coverage-gaps`.",
        "Run the direct check → `drmm-run-quick-job` with the run request.",
    ],
    quit="the connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call or returns rate_limited; a result block says the step stopped or failed; the user says no or does not answer; or Agent Health Direct-Check is missing from the account (report the findings and describe the check in plain words).",
    quit_before="**Empty scope.** The scope has 0 devices: say the scope appears empty and give no verdict. Never report green.",
    first_release=("0.1.0", "29 Oct 2026"),
    changelog="Agent version ranking, long-offline split, direct check through the Quick Job path.",
    changelog_newer=["0.2.0 (9 Dec 2026) — Promoted from the backlog to Q4 2026. The direct check is handed to `drmm-run-quick-job` as a run request (`references/run-request.md`); this Skill no longer calls `create_job` or `get_job_status`, and the copy of the Quick Job path reference is removed. Fixes from the 9 Dec live read: the agent version comes from the `Datto RMM` row of `list_device_software` (device records carry none), capped by `max_software_reads`; server or workstation comes from the OS name, never `device_type`; online devices with an old `lastSeen` are labelled check-in stale; devices with no OS or an ESXi host are set apart; a scope with nothing online gets no colour; coverage (read of matched) is stated in every answer. `usrUDF` defaults to 0, so the check writes no UDF unless the user names one."],
    does=("Finds agents that are behind the newest version in use, have no version in the software list, are online but not checking in, or have been offline a long time, and hands the direct health check on one device at a time to Run Quick Job, which waits for your yes.\n\n"
          "1. **Read.** Online state, last check-in, and the agent version from each device's software list.\n2. **Rank.** A script puts servers first and the furthest behind first.\n3. **Check.** You pick a device. The Skill writes a run request for Agent Health Direct-Check and hands it to Run Quick Job."),
    never=["Call the newest version in your scope the latest release", "Call a device offline because its last check-in is old", "Claim coverage against your network: that data is not in the public API", "Repair or deploy agents"],
    ask=["`drmm-agent-coverage-and-health \"Northwind Legal\"`", "`drmm-agent-coverage-and-health \"the whole account\"`", "`drmm-agent-coverage-and-health \"NWL-WS07\"`", "Add `html` for a styled page."],
    readme_extra="## About the data\n\nDevice records carry no agent version. The Skill reads it from the `Datto RMM` row of each device's software list, one call per device, up to `max_software_reads`. The latest agent release is not in the data, so \"newest\" means the highest version found in your scope. Last check-in can lag days behind on a device that is online; the Skill labels that \"check-in stale\" and does not call the device offline. Coverage against your network (devices with no agent at all) needs Active Directory or network discovery lists that the public API does not offer.\n\n## Approving a step\n\nThe direct check reads agent services and connectivity and contacts the RMM servers. It writes a UDF only if you name one. Run Quick Job shows the preview and waits for your yes.\n\n",
    gaps=[
        "**No latest-release source.** The Skill uses the newest version seen in the scope and says so.",
        "**Agent version costs one call per device.** It is read from `list_device_software`, not the device record, so large scopes are capped by `max_software_reads` and the rest show \"version not read\".",
        "**A missing `Datto RMM` row means not known.** Seen on 9 Dec on an online Windows 11 device with 33 other rows. Cause not known.",
        "**Version string format is not verified.** Live versions jump from 4.4.x to 15.2.x. The script compares dotted numbers, which orders these correctly, but the meaning of the jump is not confirmed.",
        "**`lastSeen` lags on online devices.** On 9 Dec several online servers showed a `lastSeen` 2 to 6 days old. The Skill labels them check-in stale and does not call them offline.",
        "**No coverage against the network.** Network discovery and Active Directory lists are not in the public API, so devices with no agent are invisible. The Skill covers agent health only and says so on every report.",
        "**Agent Health Direct-Check is Windows only.** macOS and Linux devices get findings but no check.",
        "**The Skill does not repair or deploy agents.** Deployment by Group Policy or Intune is a plain-words suggestion.",
        "**Long-offline devices belong to the stale-device Skill.** Their count is shown and handed over.",
    ],
    example="""```
Agent Coverage and Health v0.2.0 · last updated 9 Dec 2026 · reads first, hands checks to Run Quick Job · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading devices, check-in times and agent versions for Northwind Legal. Expect a minute. Nothing runs from this Skill: each check waits for your yes in Run Quick Job.
Tip: say "drmm-agent-coverage-and-health readme" for the full guide and all parameters.
```

# Agent Coverage and Health: Northwind Legal
**9 Dec 2026 15:50 UTC** · 9 of 9 devices read · 6 online · 2 offline · 1 without an agent

## 🟠 3 online devices need a look; 1 long offline
Newest seen in this scope is **15.2.0.12507**. That is the newest in your devices, not necessarily the latest release.

## Agent versions in use
| Version | Devices |
|---|---|
| 15.2.0.12507 | 5 |
| 4.4.11965.11965 | 1 |

## Needs a look (online)
| # | Device | Site | Type | Agent version | Last check-in | Why it ranks here |
|---|---|---|---|---|---|---|
| 1 | NWL-SRV02 | Northwind Legal | Server | 15.2.0.12507 | 6.2 days ago | Online, but last check-in 6.2 days ago |
| 2 | NWL-WS07 | Northwind Legal | Workstation | not in software list | 2 hours ago | No "Datto RMM" row in the software list |
| 3 | NWL-WS03 | Northwind Legal | Workstation | 4.4.11965.11965 | 1 hour ago | 1 version behind the newest seen |

## Offline
| Device | Site | Type | Agent version | Last reported |
|---|---|---|---|---|
1 device offline more than 30 days: hand to drmm-stale-and-ghost-devices.

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Run a direct health check on NWL-SRV02 | Diagnose | Agent Health Direct-Check [WIN] — in your account | Your yes in Run Quick Job |

**To start:** reply "check 1". I will hand it to Run Quick Job, which shows exactly what will run on NWL-SRV02 and waits for your yes.

## Jobs run
None.

---
**Coverage:** Agent Coverage and Health v0.2.0 (alpha) · 9 of 9 devices read · software lists read 6 of 6 online agent devices · newest version seen 15.2.0.12507, not the latest release · 1 without an agent set apart · agent health only: coverage against the network is not available through the public API""",
)
