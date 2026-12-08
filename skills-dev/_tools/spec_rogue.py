SPEC = dict(
    name="drmm-rogue-and-competing-tool-cleanup", quarter="backlog",
    title="Rogue and Competing Tool Cleanup",
    acts=True,
    script="tool_classify.py",
    execution="read and act — every action needs the user's explicit yes",
    question="Which devices still run another RMM or an unauthorised remote tool, and which are leftovers I can remove?",
    desc=("Finds devices in a Datto RMM account, a site or one device that run another RMM or a remote-access tool, separates leftovers from a migration the user names from tools nobody expected, and removes a tool from one device at a time, only after the user's explicit yes to an exact preview. "
          "Matches software lists against a bundled catalogue of other RMM, remote-access and tunnel products plus the customer's own list, never flags Datto RMM or other Kaseya products, and uses the account's own uninstaller Components. "
          "Counts and ranking come from a bundled script. Use this whenever the user asks which devices still have another RMM, ConnectWise, N-able or Ninja agents after a migration, who has TeamViewer, AnyDesk or other remote tools installed, shadow remote access, or to remove a competing agent. For who has any one application and which version, use drmm-software-finder."),
    starting="reading the software lists and software filters for [scope]. Expect [a minute | several minutes]. Nothing is removed unless you approve it.",
    params=[
        ["`scope`", "required", "One device, a site, a list of sites, or the account. Ask if missing."],
        ["`expected_gone`", "none", "Products the user says should no longer be there, in plain words (\"ConnectWise Automate at Northwind Legal\"). Only these are labelled \"expected leftover\". Nothing is assumed."],
        ["`extra_watch`", "none", "Extra product names to watch, for example the customer's banned tools. Reported as \"customer list\"."],
        ["`max_devices`", "60", "Software lists read per run. Above this, use the account's software filters first, then ask for sites."],
        ["`timezone`", "the user's", "UTC if unknown, and say so."],
        ["`html`", "off", "On when the message contains the word `html`."],
    ],
    tools=[
        ["Filters", "`list_default_filters`, `list_custom_filters`", "Software-based filters for competing tools narrow the account scope before any list is read."],
        ["Devices", "`list_devices` (`site_uid`), `get_device`", "Online flag, type, site. Max 100 per page."],
        ["Software", "`get_device_software`", "One call per device. Can time out on large lists: report the gap, do not loop."],
        ["Components", "`list_components` (50 per page)", "Find the uninstaller for the product by name; read `variables`."],
        ["Run, poll", "`create_job`, `get_job_status`", "Only through the Quick Job path."],
    ],
    gather=[
        "**Resolve the scope** and the `expected_gone` and `extra_watch` lists. Echo them back in one line.",
        "**Narrow first.** Use the account's software-based filters for competing tools where they exist. Otherwise read software lists per site up to `max_devices` and ask which sites to cover. Say what was left out.",
        "**Read each device's software list.** A list that could not be read is counted as \"not read\", never as clean.",
        "**Run the script:** `python3 scripts/tool_classify.py` with the lists and parameters. Use its output as written.",
    ],
    rules=[
        "**Datto RMM and other Kaseya products are never a finding.** The script ignores the Datto agent and its remote tool, and Kaseya VSA (9 and X) and Pulseway. They are not competitors.",
        "**The Skill never decides on its own that a tool is a leftover.** Only a product the user named in `expected_gone` is labelled \"expected leftover\". Everything else is \"unexpected\" and the report asks the user. MSPs use several tools on purpose.",
        "**Removing a remote tool can cut off technicians' own access.** Every removal preview opens with a bold warning that remote access through that tool ends, and the user types the tool's name to run it. For a server the user also types the hostname.",
        "**Software lists come from the audit** and can be up to 24 hours old. Say when the list was read.",
    ],
    reasoning=[
        "A match is on the software name only, case-insensitive, with the name shown as installed. A match says the software is installed, not that it is running or that anyone uses it. The connector cannot tell. Say so once.",
        "Tiers (set by the script): 1 an unexpected competing RMM; 2 a leftover from a migration the user named; 3 a remote-access tool or tunnel on a server; 4 a remote-access tool or tunnel elsewhere.",
        "Some catalogue entries carry a note: Splashtop (Datto RMM can use it for its own remote control) and VNC servers such as TightVNC (Datto RMM Components can deploy them). The software name cannot tell a Datto RMM deployment from another one, so label the row \"unexpected\" as usual, show the note beside it, and ask the user to check the device's job history before acting. Never offer to remove these on the Skill's own judgement.",
        "A device with several tools gets one line listing all of them. Counts are devices, not installs.",
        "The catalogue is `scripts/catalogue.json`: 108 products, matched on the installed software name only. Anything outside it is found through `extra_watch`. A tunnel or VPN tool (for example Tailscale) is listed as unexpected for the user to judge, not as wrong.",
    ],
    act="""## Remove (one device, one tool, after the user picks)

The user picks a row and a tool ("remove 2 teamviewer"). Then follow the Quick Job path.

1. **Find the uninstaller** in the account's Components by the product's name. Use the account's variables exactly. If there is none, give a plain-words suggestion and stop. Never write an uninstall command.
2. **Preview** with the bold warning: **this removes [tool] from [hostname]. Remote access through it ends.** Name the logged-on user and whether the tool is in use as far as the data shows. State what the uninstaller changes from its own description, labelled "impact from the component's description" when it is not in the Skill's own notes.
3. **Approval:** the user types the tool name (and the hostname for a server). A button alone is not enough.
4. **Run, poll, read stdout and stderr.** "Success" with an error in stderr is "ran, no result".
5. **Verify.** Read the software list again. It comes from the audit and may still show the tool for up to 24 hours: say so, and do not call the removal failed on that basis alone. Use the job output as the first evidence, the list later. A manual Run audit on the device in the console refreshes it at once.

**Stop** after the first failed step.
""",
    output="""```markdown
# Rogue and Competing Tool Cleanup: [scope]
**[date time tz]** · [n devices, n software lists read] · [window of the audit] · Coverage below

## [🔴|🟠|🟢] [Verdict: n devices run a competing RMM nobody expected, n have leftovers you named]
[One or two sentences, numbers in **bold**.]

## Found (online)
| # | Device | Site | Type | Tool installed | Label | Why it ranks here |
|---|---|---|---|---|---|---|

## By tool
| Tool | Label | Devices |
|---|---|---|

## Last known (offline)
| Device | Site | Tool installed | Label |
|---|---|---|---|

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|

**To start:** reply "remove 1 [tool]". I will show exactly what will run on [hostname] and wait for your yes.

## Jobs run
[Table from the Quick Job path, or "None".]

---
**Coverage:** Rogue and Competing Tool Cleanup v0.1.0 (alpha) · [software lists read of devices in scope] · [not read: n] · catalogue: [n] products + customer list · installed, not necessarily running · [gaps] · [non-default parameters]
```

Rules: servers first; action rows start with a verb; raw software names only as installed; no IP or MAC addresses. When `html` is on, deliver the same content as a styled page.""",
    handoffs=[
        "Who has any other application and which version → `drmm-software-finder`.",
        "One device in detail → `drmm-device-quick-look`.",
        "Dead or duplicate device records → `drmm-stale-and-ghost-devices`.",
        "Security products rather than RMM or remote tools → `drmm-security-coverage-gaps`.",
    ],
    quit="the connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call; the device goes offline before a step; a job fails; the user says no or does not answer; or no uninstaller exists in the account.",
    changelog="Detection, labelling against what the user names, removal through the account's uninstaller.",
    does=("Finds devices that run another RMM or a remote-access tool, tells leftovers you named from tools nobody expected, and removes one tool from one device at a time, only after your yes.\n\n"
          "1. **Read.** Software lists for your scope, matched against a catalogue of 108 RMM, remote-access and tunnel products.\n2. **Label.** Only tools you name as \"expected gone\" are called leftovers. Everything else is \"unexpected\" and is yours to judge.\n3. **Remove.** You pick a device and a tool. The Skill previews the account's uninstaller and waits for your yes; you type the tool's name."),
    never=["Flag Datto RMM or other Kaseya products (VSA, VSA X, Pulseway)", "Decide that a tool is a leftover without you saying so", "Write an uninstall command or script"],
    ask=["`drmm-rogue-and-competing-tool-cleanup \"Northwind Legal\" expected_gone \"ConnectWise Automate\"`", "`drmm-rogue-and-competing-tool-cleanup \"all customers\" extra_watch \"RustDesk\"`", "`drmm-rogue-and-competing-tool-cleanup \"NWL-WS07\"`", "Add `html` for a styled page."],
    readme_extra="## About the data\n\nSoftware lists come from the audit and can be up to 24 hours old. A match says the software is installed, not that it is running.\n\n## Approving a step\n\nRemoving a remote tool can end technicians' access through it. The preview says so in bold and you type the tool's name. For a server you also type the hostname.\n\n",
    gaps=[
        "**Installed is not running.** The connector cannot show whether a tool is running or in use. The Skill says so and leaves the call to the user.",
        "**The rule for leftover versus live shadow IT is the user's.** Open question from the scope, answered conservatively: only a product the user names counts as a leftover.",
        "**Second confirmation for removals.** The Skill asks for the tool name typed (and the hostname for servers) because a removal can end the MSP's own access. Open question: whether the product team wants this by default.",
        "**Catalogue matches names only.** 108 products, matched on the installed software name. The public tools give no process list and no network data, so executable names and domains are not used. A renamed or portable copy is not found. Anything else needs `extra_watch`. Add products by editing `scripts/catalogue.json`; the Skill never edits it.",
        "**Detection tested read-only on four test-tenant sites (102 devices), through the app's REST helper and not through the connector.** The connector flow and the removal step are untested.",
        "**Generic names can match too much.** Very short or common names were left out on purpose, and short names match as whole words. Check any odd match before acting on it.",
        "**Uninstallers differ per account and product.** Components exist for ConnectWise Control and Automate, N-able, Ninja, TeamViewer, LogMeIn, Splashtop and Naverisk; others are suggestions only.",
        "**Software list reads can time out** on large devices; the Skill reports the gap and counts the list as not read.",
    ],
    example="""```
Rogue and Competing Tool Cleanup v0.1.0 · last updated 29 Oct 2026 · reads first, acts only after your yes · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the software lists and software filters for Northwind Legal. Expect a minute. Nothing is removed unless you approve it.
Tip: say "drmm-rogue-and-competing-tool-cleanup readme" for the full guide and all parameters.
```

# Rogue and Competing Tool Cleanup: Northwind Legal
**29 Oct 2026 15:05 UTC** · 9 devices, 9 software lists read · lists up to 24 hours old

## 🟠 Two devices have leftovers you named, one has a remote tool nobody expected
**NWL-SRV01** and **NWL-WS07** still have ConnectWise Automate, which you said should be gone.

## Found (online)
| # | Device | Site | Type | Tool installed | Label | Why it ranks here |
|---|---|---|---|---|---|---|
| 1 | NWL-SRV01 | Northwind Legal | Server | LabTech Software Agent | Expected leftover | Leftover from a migration you named |
| 2 | NWL-WS07 | Northwind Legal | Workstation | LabTech Software Agent | Expected leftover | Leftover from a migration you named |
| 3 | NWL-WS03 | Northwind Legal | Workstation | AnyDesk 8.0 | Unexpected | Remote-access tool |

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Remove ConnectWise Automate from NWL-SRV01 | Fix | ConnectWise Automate uninstaller — in your account | Your yes, tool name and hostname typed |

**To start:** reply "remove 1 connectwise automate". I will show exactly what will run on NWL-SRV01 and wait for your yes.

---
**Coverage:** Rogue and Competing Tool Cleanup v0.1.0 (alpha) · 9 of 9 software lists read · catalogue: 108 products · installed, not necessarily running · expected gone: ConnectWise Automate""",
)
