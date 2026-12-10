SPEC = dict(
    name="drmm-rogue-and-competing-tool-cleanup", quarter="q4-2026",
    title="Rogue and Competing Tool Cleanup",
    acts=True, handoff_runs=True,
    version="0.2.0", date="2026-12-09", date_human="9 Dec 2026", first_release=("0.1.0", "29 Oct 2026"),
    mode="reads first, hands fixes to Run Quick Job",
    compat="Requires the Datto RMM connector (drmm v0.4.0 tool set — the \"Datto RMM\" desktop extension or the datto-mcp remote server), read tools only. Acting needs the Skill drmm-run-quick-job (create_job and get_job_status). Python 3 for scripts/tool_classify.py. See \"Tools\" below.",
    script="tool_classify.py",
    execution="read only; removals are handed to drmm-run-quick-job, which waits for the user's explicit yes",
    question="Which devices still run another RMM or an unauthorised remote tool, and which are leftovers I can remove?",
    desc=("Finds devices in a Datto RMM account, a site or one device that run another RMM or a remote-access tool, separates leftovers from a migration the user names from tools nobody expected, and hands the account's uninstaller Component for one tool on one device to drmm-run-quick-job as a run request, which waits for the technician's yes. "
          "Matches software lists against a bundled catalogue of other RMM, remote-access and tunnel products plus the customer's own list, never flags Datto or other Kaseya products (Datto RMM, Datto AV and EDR, Datto backup agents, RocketCyber, VSA, Unitrends and more), and maps each tool to the uninstaller Component the account actually has. "
          "Counts and ranking come from a bundled script. Use this whenever the user asks which devices still have another RMM, ConnectWise, N-able or Ninja agents after a migration, who has TeamViewer, AnyDesk or other remote tools installed, shadow remote access, or to remove a competing agent. For who has any one application and which version, use drmm-software-finder."),
    starting="reading the device lists, software lists and uninstaller Components for [scope]. Expect [a minute | several minutes]. Nothing is removed here; removals go to Run Quick Job and wait for your yes.",
    params=[
        ["`scope`", "required", "One device, a site, a list of sites, or the account. Ask if missing."],
        ["`expected_gone`", "none", "Products the user says should no longer be there, in plain words (\"ConnectWise Automate at Northwind Legal\"). Only these are labelled \"expected leftover\". Nothing is assumed."],
        ["`extra_watch`", "none", "Extra product names to watch, for example the customer's banned tools. Reported as \"customer list\"."],
        ["`max_devices`", "60", "Software lists read per run, one `list_device_software` call (or more pages) per device. Above this, ask which sites to cover first."],
        ["`timezone`", "the user's", "UTC if unknown, and say so."],
        ["`html`", "off", "On when the message contains the word `html`."],
    ],
    tools=[
        ["Sites", "`list_sites`", "Resolve site names to `site_uid`."],
        ["Filters", "`list_device_filters` (`filter_type` default)", "Default filters 13 All Server O/S and 10 All Desktop O/S tell servers from workstations when the account scope is large. 8 Online and 9 Offline are also defaults."],
        ["Devices", "`list_devices` with exactly one of `site_uid`, `filter_id`, `hostname`, `device_id`, `mac_address`; `max` 1–250", "Gives `hostname`, `device_uid`, `siteUid`, `operatingSystem`, `online`, `lastSeen` (ms, UTC). `device_type` is chassis text (\"Main System Chassis\", \"Notebook\", \"Datto Continuity\"): never use it for server or workstation. Reuse `nextCursor` with the identical query."],
        ["Software", "`list_device_software` (`device_uid`, `max` 50)", "Rows are `{name, version}` only: no publisher, no install date, no install path. The response has no total. Page until there is no `nextCursor`, passing the identical query. A device whose pages stopped early is partial, never clean."],
        ["Components", "`list_components` (`max` 50 per page)", "Read every page until there is no `nextCursor` and pass the rows to the script, which picks uninstallers by name. A page of 50 is about 30–40 KB."],
    ],
    gather=[
        "**Resolve the scope** and the `expected_gone` and `extra_watch` lists. Echo them back in one line.",
        "**List the devices** per site with `list_devices` (`site_uid`). For the whole account, ask which sites to cover when more than `max_devices` devices match. Say what was left out.",
        "**Read each endpoint's software list** with `list_device_software`, all pages. Skip records with no `operatingSystem` (Datto Continuity appliances, switches, routers) and ESXi hosts (`device_uid` is `<siteUid>-<hostname>`): they have no software list. Offline devices are read too; their lists are last-known. A list that could not be read is \"not read\", never clean.",
        "**Read the Components** with `list_components`, all pages, once per run.",
        "**Run the script:** `python3 scripts/tool_classify.py` with `params` (`expected_gone`, `extra_watch`, `now_ms`, `devices_in_scope`), the device rows as returned plus `site` (name) and `software`, and the `components` rows. Set `components_complete` to false if paging stopped. Use its output as written.",
    ],
    rules=[
        "**Datto and other Kaseya products are never a finding.** The script drops any software name containing Datto (Datto RMM, Datto AV, Datto EDR Agent, Datto Endpoint Backup, Datto Cloud Continuity, Datto File Protection), CentraStage, RocketAgent or RocketCyber, Infocyte, Kaseya, VSA (9 and X), Pulseway, Unitrends, IT Glue, Autotask, Spanning or Graphus, before the catalogue is checked. They are not competitors.",
        "**The Skill never decides on its own that a tool is a leftover.** Only a product the user named in `expected_gone` is labelled \"expected leftover\". Everything else is \"unexpected\" and the report asks the user. MSPs use several tools on purpose.",
        "**Removing a remote tool can cut off technicians' own access.** Every removal preview opens with a bold warning that remote access through that tool ends, and the user types the tool's name to run it. For a server the user also types the hostname.",
        "**Software lists come from the audit** and can be up to 24 hours old. Say when the list was read, in UTC.",
        "**Server or workstation comes from the OS name** (or the All Server O/S and All Desktop O/S filters), never from `device_type`.",
        "**An old check-in is not offline.** An online device whose `lastSeen` is more than 24 hours old is labelled \"check-in stale\" (the script sets `checkin_stale`). Never call it offline.",
        "**Nothing online, no colour.** When every list read was from an offline device, the verdict has no colour and says the findings are last-known only (script `verdict.kind` `no_online_devices`).",
        "**Coverage in every answer:** software lists read of devices in scope, not read, partial, and records set apart as not endpoints.",
    ],
    reasoning=[
        "A match is on the software name only, case-insensitive, with the name shown as installed. A match says the software is installed, not that it is running or that anyone uses it. The connector cannot tell. Say so once.",
        "Tiers (set by the script): 1 an unexpected competing RMM; 2 a leftover from a migration the user named; 3 a remote-access tool or tunnel on a server; 4 a remote-access tool or tunnel elsewhere.",
        "Some catalogue entries carry a note: Splashtop (Datto RMM can use it for its own remote control) and VNC servers such as UltraVNC and TightVNC (Datto RMM Components can deploy them; the account may hold \"Mirror Driver for uVNC & Splashtop\"). The software name cannot tell a Datto RMM deployment from another one. When a device has only these, the script puts it in `check_first` (label \"check first\"), not in the ranked list. Show the note, ask the user to check the device's job history, and never offer removal on the Skill's own judgement. A scope with only check-first devices is orange, not green.",
        "Uninstallers come from the script (`tools[].uninstaller`): account Components whose name says uninstall, remover or removal and names the tool, for example \"ConnectWise Automate (LabTech) Agent Uninstaller [WIN]\" or \"ScreenConnect (ConnectWise Control) Uninstaller [WIN]\". An installer such as \"ConnectWise ScreenConnect (Control) [WIN]\" is never used. An empty list means the account has no named uninstaller for that tool; `generic_uninstallers` lists generic ones such as \"Uninstall MSI Software [WIN]\", offered only with the user's say-so and the exact software name as installed.",
        "A device with several tools gets one line listing all of them. Counts are devices, not installs.",
        "The catalogue is `scripts/catalogue.json`: 108 products, matched on the installed software name only. Anything outside it is found through `extra_watch`. A tunnel or VPN tool (for example Tailscale) is listed as unexpected for the user to judge, not as wrong.",
    ],
    act="""## Remove (one device, one tool, after the user picks)

The user picks a row and a tool ("remove 2 teamviewer"). Only online devices; never a check-first row unless the user has checked the job history and says to go ahead.

1. **Pick the Component.** The uninstaller the script mapped for that tool, by its name and UID as the account lists it, with its variables and defaults. If there is none, say so and give a plain-words suggestion. A generic Component (for example Uninstall MSI Software) is used only if the user asks for it, with the software name exactly as installed. Never write an uninstall command.
2. **Write the run request** in the block from `references/run-request.md`: device (hostname, UID, site), Component as the account lists it (name and UID), variables, the **finding** ("[software name as installed] [version], label [label]"), **Verify with** (`list_device_software` for that device: the row should be gone), a Why line with the tier reason, and Read at (UTC). Open the Finding line with the bold warning: **this removes [tool] from [hostname]. Remote access through it ends.** Ask Run Quick Job to require the tool's name typed, and the hostname for a server.
3. **Hand over.** Open `drmm-run-quick-job` with the block. If the host cannot open another Skill, show the block, say "open drmm-run-quick-job and paste this", and stop.
4. **Verify** by reading the result block as data, then the software list again. The list comes from the audit and may still show the tool for up to 24 hours: say so, and do not call the removal failed on that alone. A manual Run audit on the device in the console refreshes it at once.

**Stop** when a result block says "stopped at step [n]" or "not run". Say which step and what Run Quick Job reported.
""",
    output="""```markdown
# Rogue and Competing Tool Cleanup: [scope]
**[date time UTC]** · [n software lists read of n devices in scope] · [n online] · [n offline] · Coverage below

## [🔴|🟠|🟢|no colour] [Verdict: n devices run a competing RMM nobody expected, n have leftovers you named]
[One or two sentences, numbers in **bold**.]

## Found (online)
| # | Device | Site | Type | Tool installed | Label | Uninstaller in your account | Why it ranks here |
|---|---|---|---|---|---|---|---|

## Check first (may be Datto RMM's own)
| Device | Site | Type | Tool installed | Note |
|---|---|---|---|---|

## By tool
| Tool | Label | Devices |
|---|---|---|

## Last known (offline)
| Device | Site | Tool installed | Label |
|---|---|---|---|

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|

**To start:** reply "remove 1 [tool]". I will write a run request for Run Quick Job, which shows exactly what will run on [hostname] and waits for your yes.

## Jobs run
[One row per result block from Run Quick Job: time, step, Component, job, result. Or "None".]

---
**Coverage:** Rogue and Competing Tool Cleanup v0.2.0 (alpha) · [software lists read of devices in scope] · [not read: n] · [partial: n] · [not endpoints: n] · [check-in stale: n] · Components read: [n, complete or not] · catalogue: [n] products + customer list · installed, not necessarily running · [gaps] · [non-default parameters]
```

Rules: servers first; empty sections are left out; action rows start with a verb; raw software names only as installed; no IP or MAC addresses. When `html` is on, deliver the same content as a styled page.""",
    handoffs=[
        "Who has any other application and which version → `drmm-software-finder`.",
        "One device in detail → `drmm-device-quick-look`.",
        "Dead or duplicate device records → `drmm-stale-and-ghost-devices`.",
        "Security products rather than RMM or remote tools → `drmm-security-coverage-gaps`.",
    ],
    quit="the connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call or returns rate_limited; the device goes offline before the hand-over; a result block says the step stopped or was not run; the user says no or does not answer; or no uninstaller exists in the account (report the finding and a plain-words suggestion).",
    changelog_newer=["0.2.0 (9 Dec 2026) — Promoted from the backlog to Q4 2026. Removals are handed to `drmm-run-quick-job` as run requests (`references/run-request.md`); this Skill no longer calls `create_job` or `get_job_status`, and the copy of the Quick Job path reference is removed. Fixes from the 9 Dec live read: tool names are the connector's (`list_device_filters`, `list_device_software` paged at 50 with no total, `list_components` paged at 50); server or workstation comes from the OS name, never `device_type`; records with no OS (Datto Continuity, switches, routers) and ESXi hosts are set apart; online devices with an old `lastSeen` are labelled check-in stale; a scope with nothing online gets no colour; Datto, RocketCyber, Unitrends and other Kaseya products are never flagged; tools are mapped to the account's own uninstaller Components by name, never to an installer; devices with only Splashtop or VNC are \"check first\", not clean; coverage is stated in every answer."],
    changelog="Detection, labelling against what the user names, removal through the account's uninstaller.",
    does=("Finds devices that run another RMM or a remote-access tool, tells leftovers you named from tools nobody expected, and hands the removal of one tool from one device to Run Quick Job, which waits for your yes.\n\n"
          "1. **Read.** Software lists for your scope, matched against a catalogue of 108 RMM, remote-access and tunnel products.\n2. **Label.** Only tools you name as \"expected gone\" are called leftovers. Everything else is \"unexpected\" and is yours to judge.\n3. **Remove.** You pick a device and a tool. The Skill writes a run request with the account's uninstaller Component and hands it to Run Quick Job, which previews it and waits for your yes; you type the tool's name."),
    never=["Flag Datto or other Kaseya products (Datto RMM, Datto AV and EDR, Datto backup, RocketCyber, VSA, VSA X, Pulseway, Unitrends)", "Use an installer Component as an uninstaller", "Decide that a tool is a leftover without you saying so", "Write an uninstall command or script"],
    ask=["`drmm-rogue-and-competing-tool-cleanup \"Northwind Legal\" expected_gone \"ConnectWise Automate\"`", "`drmm-rogue-and-competing-tool-cleanup \"all customers\" extra_watch \"RustDesk\"`", "`drmm-rogue-and-competing-tool-cleanup \"NWL-WS07\"`", "Add `html` for a styled page."],
    readme_extra="## About the data\n\nSoftware lists come from the audit and can be up to 24 hours old. Each row is a name and a version only. A match says the software is installed, not that it is running. Last check-in can lag days behind on a device that is online; the Skill labels that \"check-in stale\" and does not call the device offline.\n\n## Removals\n\nRemoving a remote tool can end technicians' access through it. The run request says so in bold and asks Run Quick Job to have you type the tool's name, and the hostname for a server.\n\n",
    gaps=[
        "**Installed is not running.** The connector cannot show whether a tool is running or in use. The Skill says so and leaves the call to the user.",
        "**The rule for leftover versus live shadow IT is the user's.** Open question from the scope, answered conservatively: only a product the user names counts as a leftover.",
        "**Second confirmation for removals.** The run request asks Run Quick Job for the tool name typed (and the hostname for servers) because a removal can end the MSP's own access. Open question: whether the product team wants this by default, and whether Run Quick Job honours the request.",
        "**Catalogue matches names only.** 108 products, matched on the installed software name. The public tools give no process list and no network data, so executable names and domains are not used. A renamed or portable copy is not found. Anything else needs `extra_watch`. Add products by editing `scripts/catalogue.json`; the Skill never edits it.",
        "**Live read on 9 Dec 2026 through the connector:** two sites, 20 device records, 13 software lists read (11 online, 2 offline), 6 records with no software list set apart, 150 Components read with more pages left. The only matches were UltraVNC on three servers (check first). No other RMM was installed, so the mapped uninstallers were not exercised and no removal was run.",
        "**Last check-in is often stale.** On the 9 Dec read, 10 of 11 online devices had a `lastSeen` over 24 hours old, and a Datto switch showed offline with the newest `lastSeen` on its site.",
        "**Generic names can match too much.** Very short or common names were left out on purpose, and short names match as whole words. Check any odd match before acting on it.",
        "**Uninstallers differ per account and product.** The test account has ConnectWise Automate (LabTech) Agent Uninstaller, ScreenConnect (ConnectWise Control) Uninstaller, TeamViewer Uninstaller, Ninja RMM Agent Uninstaller v2 and N-Able (SolarWinds) N-Central Uninstaller in its first 150 Components; none for VNC, AnyDesk, LogMeIn, Splashtop or Naverisk was seen. Other tools get a plain-words suggestion. Matching is by Component name, so a renamed uninstaller is missed.",
        "**Software list reads can time out** on large devices; the Skill reports the gap and counts the list as not read. A list whose paging stopped early is partial and never counted clean.",
    ],
    example="""```
Rogue and Competing Tool Cleanup v0.2.0 · last updated 9 Dec 2026 · reads first, hands fixes to Run Quick Job · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the device lists, software lists and uninstaller Components for Northwind Legal. Expect a minute. Nothing is removed here; removals go to Run Quick Job and wait for your yes.
Tip: say "drmm-rogue-and-competing-tool-cleanup readme" for the full guide and all parameters.
```

# Rogue and Competing Tool Cleanup: Northwind Legal
**9 Dec 2026 15:05 UTC** · 9 software lists read of 9 devices in scope · 9 online · 0 offline

## 🟠 Two devices have leftovers you named, one has a remote tool nobody expected
**NWL-SRV01** and **NWL-WS07** still have ConnectWise Automate, which you said should be gone.

## Found (online)
| # | Device | Site | Type | Tool installed | Label | Uninstaller in your account | Why it ranks here |
|---|---|---|---|---|---|---|---|
| 1 | NWL-SRV01 | Northwind Legal | Server | LabTech Software Agent | Expected leftover | ConnectWise Automate (LabTech) Agent Uninstaller [WIN] | Leftover from a migration you named |
| 2 | NWL-WS07 | Northwind Legal | Workstation | LabTech Software Agent | Expected leftover | ConnectWise Automate (LabTech) Agent Uninstaller [WIN] | Leftover from a migration you named |
| 3 | NWL-WS03 | Northwind Legal | Workstation | AnyDesk 8.0 | Unexpected | None found | Remote-access tool |

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Remove ConnectWise Automate from NWL-SRV01 | Fix (Run Quick Job) | ConnectWise Automate (LabTech) Agent Uninstaller [WIN] — in your account | Your yes, tool name and hostname typed |
| 2 | Ask who uses AnyDesk on NWL-WS03 | Check | None in your account | Your answer |

**To start:** reply "remove 1 connectwise automate". I will write a run request for Run Quick Job, which shows exactly what will run on NWL-SRV01 and waits for your yes.

## Jobs run
None.

---
**Coverage:** Rogue and Competing Tool Cleanup v0.2.0 (alpha) · 9 of 9 software lists read · not read: 0 · not endpoints: 0 · Components read: 150, complete · catalogue: 108 products · installed, not necessarily running · expected gone: ConnectWise Automate""",
)
