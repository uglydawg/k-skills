SPEC = dict(
    name="drmm-shadow-ai-inventory", quarter="q4-2026", title="Shadow AI Inventory", acts=False, script="ai_match.py", execution="read only",
    version="0.2.0", date="2026-12-09", date_human="9 Dec 2026", first_release=("0.1.0", "29 Oct 2026"),
    question="Which AI tools are installed on customer devices?",
    desc=("Read-only inventory of AI tools on the devices in a Datto RMM account or chosen sites. Opens with a start-up note (version, expected wait). Matches device software lists against a maintained catalogue of AI assistants, local model runners, coding assistants and meeting assistants, counts devices, tools and versions per customer with a bundled script, flags any AI tool on a server for review and gives a per-customer summary ready to hand over. "
          "Reads one software list per device, so it asks for sites and caps the devices read. The built-in Windows Copilot app is counted apart. Use this whenever the user asks which AI tools are installed, who uses ChatGPT, Copilot, Claude or Ollama, shadow AI, AI use per customer, or for an AI-use summary. For one named application, use drmm-software-finder."),
    starting="reading software lists for [scope] against the AI-tool catalogue, up to [max_devices] devices. Expect [a minute | several minutes]. This Skill only reads.",
    params=[["`scope`", "required", "The account, a site or a list of sites. Ask if missing."], ["`max_devices`", "25", "Software lists read per run. One list takes 1 to 3 calls of 50 rows (118 rows seen on one laptop). Above this, ask which sites to cover and say what was left out."], ["`catalogue_path`", "bundled `scripts/catalogue.json`", "A different catalogue file. The Skill never edits the catalogue."], ["`timezone`", "the user's", "UTC if unknown, and say so."], ["`html`", "off", "On when the message contains the word `html`."]],
    tools=[
        ["Sites", "`list_sites`", "Site names, UIDs and device counts (total, online, offline). `max` at most 50."],
        ["Filters", "`list_device_filters` (`filter_type` `default`, then `custom`)", "Names only; the criteria behind a filter cannot be read. The 114 default filters include no AI-tool filter. A custom filter is used only when its name names an AI tool and the user confirms it is software-based. Server filters: 13 All Server O/S, 81 All Windows Servers; ESXi: 6."],
        ["Devices", "`list_devices` (`site_uid` or `filter_id`)", "Exactly one of site_uid, filter_id, hostname, device_id, mac_address; no account-wide call. Fields used: hostname, operatingSystem, online, lastSeen (ms), siteUid, device_uid. `device_type` is chassis text and is never used. `max` at most 50."],
        ["Software", "`list_device_software` (`device_uid`)", "Rows are `{name, version}` only; version can be empty. No `total`: page with `max` 50 and pass `nextCursor` back unchanged (same `max`) until it is gone. A list whose paging stopped early is partial, never clean."],
    ],
    gather=[
        "**Resolve the scope** with `list_sites` and echo it in one line. For the whole account, show the sites with their device counts and ask which to cover when the total is above `max_devices`.",
        "**Check for an AI-tool filter.** Read `list_device_filters` default and custom once. If a filter's name names an AI tool, ask whether it is software-based and use it to narrow the devices. Otherwise say \"no AI-tool filter in the account\" and go on per site. Never treat a filter as AI-related on its name alone.",
        "**List the devices** per site with `list_devices` (`site_uid`, `max` 50). Leave out ESXi hosts (filter 6, or a device UID of the form `<siteUid>-<hostname>`) and count them. Stop at `max_devices` and name the devices and sites left out.",
        "**Read each software list** with `list_device_software`, `max` 50, paging until there is no `nextCursor`. A list that could not be read is \"not read\", never \"clean\"; a list whose paging stopped is `software_complete: false`.",
        "**Server or not.** From the OS name (`Windows Server` is a server, Windows 10/11 and macOS are workstations). For Linux or another OS that does not say, use membership of filter 13 All Server O/S, read once, only when such a device has a match; otherwise the role is unknown.",
        "**Run the script:** `python3 scripts/ai_match.py` with `params.now_ms` and, per device, hostname, site, device_uid, operating_system, online, last_seen_ms, server (true, false or null), software and software_complete. Use its output as written.",
    ],
    rules=["**Installed is not used.** A match says the software is installed, not that anyone uses it or that it is unsanctioned. The connector cannot tell. Say so once, and word findings as \"installed\", not \"in use\".", "**The catalogue needs an owner.** Print the catalogue's owner and date in Coverage. A tool outside the catalogue is not found. Never claim the inventory is complete.", "**Software lists come from the audit** and can be up to 24 hours old.",
        "**The built-in Copilot is not shadow AI.** A software row named exactly `Copilot` (or `Microsoft Copilot`) is the app that ships with Windows 11: on the test tenant it was on every Windows 11 device with the Microsoft Edge version. The script counts it apart under Built in; it never makes a device \"with AI tools\" and never sets the verdict. GitHub Copilot is a separate catalogue entry and is a finding.",
        "**Server or workstation comes from the OS name or filter membership, never `device_type`.** `device_type` is chassis text (\"Notebook\", \"Main System Chassis\"); Linux devices often say \"Server\" there.",
        "**Last seen is reported, not judged.** Show the age of `lastSeen`. An online device with `lastSeen` over 24 hours old is labelled \"check-in stale\" (the script sets `check_in_stale`), never called offline and never hidden.",
        "**Offline-only findings.** When every device with an AI tool is offline, the verdict says the tools were found on offline devices as last reported, with the count, and uses 🟠, not 🟢.",
        "**State coverage in every answer:** devices in scope, lists read, not read and partial, devices left out by the cap and ESXi hosts left out."],
    reasoning=[
        "Match is on the software name, case-insensitive: catalogue `match` entries are substrings, `match_exact` entries are whole names (so `Claude` matches but `Claude Monet Screensaver` does not). The name is shown as installed.",
        "When several rows match one tool (\"Krisp\" and \"Krisp Audio Drivers\"), the script takes the version from the shortest name, the app itself.",
        "Counts are devices, not installs. A device with two tools counts once per tool and once overall.",
        "**Review:** any AI tool on a server is listed for review, ahead of workstations. A device whose role is unknown is shown with role unknown. The Skill does not judge whether a tool is allowed. MSPs and customers decide that.",
        "Customers with no match are counted, not listed.",
    ],
    output="""```markdown
# Shadow AI Inventory: [scope]
**[date time tz]** · [n devices, n software lists read] · lists up to 24 hours old · Coverage below

## [🔴|🟠|🟢] [Verdict: n devices in n customers have AI tools installed, n of them servers]
[One or two sentences, numbers in **bold**.]

## By customer
| Customer | Devices with AI tools | Tools |
|---|---|---|

## By tool
| Tool | Category | Devices | Versions |
|---|---|---|---|

## Devices
| Device | Customer | Role | State | Last seen (age) | Tools installed |
|---|---|---|---|---|---|

## Servers to review
| Device | Customer | Tools installed |
|---|---|---|

## Built in (not counted)
Microsoft Copilot (Windows built-in) on [n] of [n] devices read.

## AI-use summary (to hand over)
[A short per-customer paragraph: which AI tools are installed, how many devices, as of the read time, installed not necessarily in use.]

---
**Coverage:** Shadow AI Inventory v0.2.0 (alpha) · [software lists read of devices in scope], [not read: n], [partial: n] · [devices left out by the cap: n, sites not covered] · [ESXi left out: n] · AI-tool filter: [name | none in the account] · catalogue: [n] tools, owner [owner], updated [date] · installed, not necessarily in use · [gaps] · [non-default parameters]
```

Rules: no IP or MAC addresses; no usernames in the hand-over summary. When `html` is on, deliver the same content as a styled page.""",
    handoffs=["One named application and its versions → `drmm-software-finder`.", "One device in detail → `drmm-device-quick-look`.", "Competing RMMs and remote tools → `drmm-rogue-and-competing-tool-cleanup`."],
    quit="the connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call; or the catalogue file cannot be read.",
    changelog="Catalogue matching, per-customer and per-tool counts, servers flagged for review.",
    changelog_newer=["0.2.0 (9 Dec 2026) — Promoted from backlog to Q4 after a live read-only test on 5 devices in 2 sites. Tool names corrected to `list_device_filters`, `list_devices` and `list_device_software` (rows `{name, version}`, no total, page with `max` 50). The account has no AI-tool filter, so the Skill reads per site with a 25-device default cap and says what was left out. Servers come from the OS name or filter 13, never `device_type`. The built-in Windows `Copilot` app is counted apart. Catalogue updated 9 Dec 2026: Grammarly, Wispr Flow, Stable Diffusion and Krisp added, exact-name matches for `Copilot` and `Claude`. The script passes `last_seen_ms` through, labels stale check-ins, counts partial and empty lists, and leaves ESXi hosts out."],
    does="Matches device software lists against a catalogue of AI assistants and local model runners and gives counts per customer, per tool and per version, with a summary ready to hand over.",
    never=["Say an AI tool is in use or not allowed", "Edit the catalogue", "Claim the inventory is complete"],
    ask=["`drmm-shadow-ai-inventory \"the whole account\"`", "`drmm-shadow-ai-inventory \"Northwind Legal\"`", "Add `html` for a styled page."],
    readme_extra="## About the catalogue\n\nThe catalogue is a file in the Skill (`scripts/catalogue.json`) with an owner and a date. A tool that is not in it is not found. Add entries to the file, or pass your own file with `catalogue_path`.\n\n",
    gaps=[
        "**The catalogue needs upkeep and an owner.** Open question from the scope: who owns it and how often it is updated. 18 tools plus the built-in Copilot as of 9 Dec 2026.",
        "**Installed is not used.** Nothing in the data shows use.",
        "**No AI-tool filter exists by default,** and the API shows filter names, not criteria. Narrowing by filter needs a custom software filter the user confirms. Without one, every device costs 1 to 3 calls, so large scopes are read by site under a cap.",
        "**Built-in Copilot is recognised by its exact name.** A Microsoft 365 Copilot app or a renamed Copilot build would need a catalogue entry.",
        "**Software rows have a name and a version only.** No publisher, install date or install path, so two products with similar names can only be told apart by the catalogue.",
        "**Output as an AI-use summary per customer** is included as a short paragraph per customer. Open question: the format the business wants.",
        "**Browser-based AI tools** (a website or a browser extension) are not in the software list and are not found.",
        "**Software lists come from the audit**, up to 24 hours old; the public API cannot start an audit.",
    ],
    example="""```
Shadow AI Inventory v0.2.0 · last updated 9 Dec 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading software lists for Northwind Legal against the AI-tool catalogue, up to 25 devices. Expect a minute. This Skill only reads.
Tip: say "drmm-shadow-ai-inventory readme" for the full guide and all parameters.
```

# Shadow AI Inventory: Northwind Legal
**9 Dec 2026 16:25 UTC** · 9 devices, 9 software lists read · lists up to 24 hours old

## 🟠 Three devices have AI tools installed, one is a server
**NWL-SRV01** has Ollama installed.

## By tool
| Tool | Category | Devices | Versions |
|---|---|---|---|
| ChatGPT desktop | assistant | 2 | 1.2025.1 (2) |
| Ollama | local_model_runner | 1 | 0.3.12 (1) |

## Built in (not counted)
Microsoft Copilot (Windows built-in) on 7 of 9 devices read.

---
**Coverage:** Shadow AI Inventory v0.2.0 (alpha) · 9 of 9 software lists read, 0 partial · AI-tool filter: none in the account · catalogue: 18 tools, owner Kaseya Automation Content Team (to be confirmed), updated 9 Dec 2026 · installed, not necessarily in use""",
)
