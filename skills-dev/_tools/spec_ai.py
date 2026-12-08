SPEC = dict(
    name="drmm-shadow-ai-inventory", quarter="backlog", title="Shadow AI Inventory", acts=False, script="ai_match.py", execution="read only",
    question="Which AI tools are installed on customer devices?",
    desc=("Read-only inventory of AI tools on the devices in a Datto RMM account or chosen sites. Opens with a start-up note (version, expected wait). Matches device software lists against a maintained catalogue of AI assistants, local model runners, coding assistants and meeting assistants, counts devices, tools and versions per customer with a bundled script, flags any AI tool on a server for review and gives a per-customer summary ready to hand over. "
          "Uses the account's software filters first and asks for sites before reading thousands of lists. Use this whenever the user asks which AI tools are installed, who uses ChatGPT, Copilot, Claude or Ollama, shadow AI, AI use per customer, or for an AI-use summary. For one named application, use drmm-software-finder."),
    starting="reading software lists for [scope] against the AI-tool catalogue. Expect [a minute | several minutes]. This Skill only reads.",
    params=[["`scope`", "required", "The account, a site or a list of sites. Ask if missing."], ["`max_devices`", "150", "Software lists read per run. Above this, use the account's software filters first, then ask for sites."], ["`catalogue_path`", "bundled `scripts/catalogue.json`", "A different catalogue file. The Skill never edits the catalogue."], ["`timezone`", "the user's", "UTC if unknown, and say so."], ["`html`", "off", "On when the message contains the word `html`."]],
    tools=[["Filters", "`list_default_filters`, `list_custom_filters`", "A software-based filter for AI tools narrows the account scope before any list is read."], ["Devices", "`list_devices` (`site_uid`)", "Online flag, type, site. Max 100 per page."], ["Software", "`get_device_software`", "One call per device. Can time out on large lists: count as not read, do not loop."]],
    gather=["**Resolve the scope** and echo it in one line.", "**Narrow first.** Use the account's software filters where they exist. Otherwise read per site up to `max_devices` and ask which sites to cover, as Software Finder does. Say what was left out.", "**Read each software list.** A list that could not be read is \"not read\", never \"clean\".", "**Run the script:** `python3 scripts/ai_match.py` with the lists. Use its output as written."],
    rules=["**Installed is not used.** A match says the software is installed, not that anyone uses it or that it is unsanctioned. The connector cannot tell. Say so once, and word findings as \"installed\", not \"in use\".", "**The catalogue needs an owner.** Print the catalogue's owner and date in Coverage. A tool outside the catalogue is not found. Never claim the inventory is complete.", "**Software lists come from the audit** and can be up to 24 hours old."],
    reasoning=["Match is on the software name, case-insensitive, against the catalogue's substrings. The name is shown as installed.", "Counts are devices, not installs. A device with two tools counts once per tool and once overall.", "**Review:** any AI tool on a server is listed for review, ahead of workstations. The Skill does not judge whether it is allowed. MSPs and customers decide that.", "Customers with no match are counted, not listed."],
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

## Servers to review
| Device | Customer | Tools installed |
|---|---|---|

## AI-use summary (to hand over)
[A short per-customer paragraph: which AI tools are installed, how many devices, as of the read time, installed not necessarily in use.]

---
**Coverage:** Shadow AI Inventory v0.1.0 (alpha) · [software lists read of devices in scope], [not read: n] · catalogue: [n] tools, owner [owner], updated [date] · installed, not necessarily in use · [gaps] · [non-default parameters]
```

Rules: no IP or MAC addresses; no usernames in the hand-over summary. When `html` is on, deliver the same content as a styled page.""",
    handoffs=["One named application and its versions → `drmm-software-finder`.", "One device in detail → `drmm-device-quick-look`.", "Competing RMMs and remote tools → `drmm-rogue-and-competing-tool-cleanup`."],
    quit="the connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call; or the catalogue file cannot be read.",
    changelog="Catalogue matching, per-customer and per-tool counts, servers flagged for review.",
    does="Matches device software lists against a catalogue of AI assistants and local model runners and gives counts per customer, per tool and per version, with a summary ready to hand over.",
    never=["Say an AI tool is in use or not allowed", "Edit the catalogue", "Claim the inventory is complete"],
    ask=["`drmm-shadow-ai-inventory \"the whole account\"`", "`drmm-shadow-ai-inventory \"Northwind Legal\"`", "Add `html` for a styled page."],
    readme_extra="## About the catalogue\n\nThe catalogue is a file in the Skill (`scripts/catalogue.json`) with an owner and a date. A tool that is not in it is not found. Add entries to the file, or pass your own file with `catalogue_path`.\n\n",
    gaps=["**The catalogue needs upkeep and an owner.** Open question from the scope: who owns it and how often it is updated. Starting list of 15 tools.", "**Installed is not used.** Nothing in the data shows use.", "**Output as an AI-use summary per customer** is included as a short paragraph per customer. Open question: the format the business wants.", "**Browser-based AI tools** (a website in a browser) are not software and are not found.", "**Software lists come from the audit**, up to 24 hours old; the public API cannot start an audit."],
    example="""```
Shadow AI Inventory v0.1.0 · last updated 29 Oct 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading software lists for Northwind Legal against the AI-tool catalogue. Expect a minute. This Skill only reads.
Tip: say "drmm-shadow-ai-inventory readme" for the full guide and all parameters.
```

# Shadow AI Inventory: Northwind Legal
**29 Oct 2026 16:25 UTC** · 9 devices, 9 software lists read · lists up to 24 hours old

## 🟠 Three devices have AI tools installed, one is a server
**NWL-SRV01** has Ollama installed.

## By tool
| Tool | Category | Devices | Versions |
|---|---|---|---|
| ChatGPT desktop | assistant | 2 | 1.2025.1 (2) |
| Ollama | local_model_runner | 1 | 0.3.12 (1) |

---
**Coverage:** Shadow AI Inventory v0.1.0 (alpha) · 9 of 9 software lists read · catalogue: 15 tools, owner Kaseya Automation Content Team (to be confirmed), updated 29 Oct 2026 · installed, not necessarily in use""",
)
