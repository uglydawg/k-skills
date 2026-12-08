SPEC = dict(
    name="drmm-agent-coverage-and-health", quarter="backlog",
    title="Agent Coverage and Health",
    acts=True,
    script="agent_versions.py",
    execution="read and act — every action needs the user's explicit yes",
    question="Which machines have an agent that is not healthy?",
    desc=("Finds devices in a Datto RMM account, a site or one device whose agent is behind the newest version in use, reports no version, or has been offline too long, and runs the account's Agent Health Direct-Check on one device at a time, only after the user's explicit yes to an exact preview. "
          "Opens with a start-up note (version, expected wait). In this first version it covers agent health only and cannot compare against Active Directory, network discovery or Intune, which the public API does not provide, and says so. Counts and ranking come from a bundled script. "
          "Use this whenever the user asks which agents are outdated, which devices run an old Datto RMM agent, agent health, agents not checking in properly, or to run a direct health check on one device. For dead and duplicate device records, use drmm-stale-and-ghost-devices."),
    starting="reading agent versions and online state for [scope]. Expect [a minute | a few minutes]. Nothing runs on any device unless you approve it.",
    params=[
        ["`scope`", "required", "One device, a site, a list of sites, or the account. Ask if missing."],
        ["`offline_days`", "30", "Offline for longer than this counts as long-offline and goes to the stale-device Skill, not to a health step."],
        ["`max_devices`", "100", "Device records per page; above this the Skill pages and says what was left out."],
        ["`timezone`", "the user's", "UTC if unknown, and say so."],
        ["`html`", "off", "On when the message contains the word `html`."],
    ],
    tools=[
        ["Devices", "`list_devices` (`site_uid`), `get_device`", "Agent version, online flag, last seen, type. Max 100 per page."],
        ["Components", "`list_components` (50 per page)", "Find Agent Health Direct-Check by name; read `variables`."],
        ["Run, poll", "`create_job`, `get_job_status`", "Only through the Quick Job path."],
    ],
    gather=[
        "**Resolve the scope.** One device, a site, or the account (list sites first). Page devices at 100 or fewer.",
        "**Per device keep:** hostname, site, type, `online`, agent version (null when not reported) and last seen (used only for offline devices).",
        "**Run the script:** `python3 scripts/agent_versions.py`. It names the newest version seen in the scope, the spread of versions, devices behind, online devices with no version, and offline devices past `offline_days`. Use its output as written.",
    ],
    rules=[
        "**The latest release is not in the data.** \"Newest seen\" is the highest version found in this scope. Say so every time, and never call it \"the latest version\".",
        "**Q4 2026 scope is agent health only.** Coverage against the network (devices with no agent at all) waits for network discovery and Active Directory lists in the public API. Say so in the report instead of implying full coverage.",
        "**`lastSeen` is not a heartbeat.** Use the online flag. Last seen is meaningful only for offline devices.",
        "**The direct check writes to a UDF.** Agent Health Direct-Check writes its summary to the UDF the user names and contacts the RMM update servers. Ask which UDF number is free, or run without one if the Component allows it. Never pick a UDF.",
        "**Deployment is a suggestion only.** Deploying an agent by Group Policy or Intune is not run by this Skill. Describe it in plain words for a technician.",
    ],
    reasoning=[
        "**Behind** means the version is lower than the newest seen in the scope. The script counts how many distinct newer versions exist, so two versions behind ranks above one.",
        "**Online with no version** means the agent reports in but the record has no version. It is listed as a finding and is a good case for the direct check.",
        "Tiers (set by the script): 1 a server two or more versions behind, or online with no version; 2 a server one version behind; 3 a workstation two or more versions behind or with no version; 4 other workstations.",
        "**Long offline** (past `offline_days`) is not an agent-health finding. Count them and hand them to `drmm-stale-and-ghost-devices`. Other offline devices are last-known.",
        "A behind agent is not proof the device is unhealthy. Say \"behind the newest seen\", and offer the direct check to find out.",
    ],
    act="""## Direct check (one device, after the user picks)

The user picks a row ("check 1"). Then follow the Quick Job path.

- Component: the account's **Agent Health Direct-Check**. It reads the agent version, services and connectivity to the RMM platform. It writes a summary to the chosen UDF and contacts the RMM update servers. Use the account's variables exactly.
- Ask which UDF number is free, or run without one if the Component allows it. Name the UDF in the preview.
- Disruption: none. Reversible: the UDF value can be overwritten. The job appears in the device's activity log.
- Run, poll, read stdout and stderr. "Success" with an error in stderr is "ran, no result".
- **Report the result as data.** State what the check found. If it shows a service stopped or a connectivity failure, say what that means in plain words and hand to a technician. This Skill does not repair agents.
- **Verify** by reading `get_device` again for version and online state. Versions come from the audit and can lag up to 24 hours; a manual Run audit on the device in the console refreshes it at once.

**Stop** after the first failed step.
""",
    output="""```markdown
# Agent Coverage and Health: [scope]
**[date time tz]** · [n devices read] · [n online] · [n offline] · Coverage below

## [🔴|🟠|🟢] [Verdict: n agents are behind, n report no version, n are long offline]
[One or two sentences, numbers in **bold**. State that "newest" means newest seen in this scope.]

## Agent versions in use
| Version | Devices |
|---|---|

## Needs a look (online)
| # | Device | Site | Type | Agent version | Why it ranks here |
|---|---|---|---|---|---|

## Offline
| Device | Site | Type | Agent version | Offline for |
|---|---|---|---|---|
[Long-offline devices go in their own line: n devices, hand to drmm-stale-and-ghost-devices.]

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|

**To start:** reply "check 1". I will show exactly what will run on [hostname] and wait for your yes.

## Jobs run
[Table from the Quick Job path, or "None".]

---
**Coverage:** Agent Coverage and Health v0.1.0 (alpha) · [devices read] · newest version seen [x], not the latest release · agent health only: coverage against the network (Active Directory, network discovery, Intune) is not available through the public API · [gaps] · [non-default parameters]
```

Rules: servers first; action rows start with a verb; no IP or MAC addresses. When `html` is on, deliver the same content as a styled page.""",
    handoffs=[
        "Dead, duplicate or orphaned device records → `drmm-stale-and-ghost-devices`.",
        "One device in detail → `drmm-device-quick-look`.",
        "Why a device is offline or unwell → `drmm-device-troubleshooter`.",
        "Antivirus and EDR coverage → `drmm-security-coverage-gaps`.",
    ],
    quit="the connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call; the device goes offline before a step; a job fails; the user says no or does not answer; or Agent Health Direct-Check is missing from the account.",
    changelog="Agent version ranking, long-offline split, direct check through the Quick Job path.",
    does=("Finds agents that are behind the newest version in use, report no version, or have been offline a long time, and runs the direct health check on one device at a time, only after your yes.\n\n"
          "1. **Read.** Agent version, online state and last seen.\n2. **Rank.** A script puts servers first and the furthest behind first.\n3. **Check.** You pick a device. The Skill previews Agent Health Direct-Check and waits for your yes."),
    never=["Call the newest version in your scope the latest release", "Claim coverage against your network: that data is not in the public API", "Repair or deploy agents"],
    ask=["`drmm-agent-coverage-and-health \"Northwind Legal\"`", "`drmm-agent-coverage-and-health \"the whole account\"`", "`drmm-agent-coverage-and-health \"NWL-WS07\"`", "Add `html` for a styled page."],
    readme_extra="## About the data\n\nThe latest agent release is not in the data, so \"newest\" means the highest version found in your scope. Versions come from the audit and can be up to 24 hours old. Coverage against your network (devices with no agent at all) needs Active Directory or network discovery lists that the public API does not offer.\n\n## Approving a step\n\nThe direct check writes a summary to a UDF you name and contacts the RMM update servers. The preview says so.\n\n",
    gaps=[
        "**No latest-release source.** Open question from the scope: where the latest agent version comes from. For 0.1.0 the Skill uses the newest version seen in the scope and says so.",
        "**No coverage against the network.** Network discovery and Active Directory lists are not in the public API, so devices with no agent are invisible. The Skill covers agent health only and says so on every report.",
        "**Agent Health Direct-Check writes a UDF**, and the Skill must ask for a free one. Open question: a variant that writes nothing.",
        "**The Skill does not repair or deploy agents.** Deployment by Group Policy or Intune is a plain-words suggestion.",
        "**Long-offline devices belong to the stale-device Skill.** Their count is shown and handed over.",
        "**Agent version string format.** The script compares dotted numbers. A product-specific format would need a small change.",
    ],
    example="""```
Agent Coverage and Health v0.1.0 · last updated 29 Oct 2026 · reads first, acts only after your yes · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading agent versions and online state for Northwind Legal. Expect a minute. Nothing runs on any device unless you approve it.
Tip: say "drmm-agent-coverage-and-health readme" for the full guide and all parameters.
```

# Agent Coverage and Health: Northwind Legal
**29 Oct 2026 15:50 UTC** · 9 devices read · 8 online · 1 offline

## 🟠 Two agents are behind, one reports no version
Newest seen in this scope is **4.4.2**. That is the newest in your devices, not necessarily the latest release.

## Agent versions in use
| Version | Devices |
|---|---|
| 4.4.2 | 5 |
| 4.3.9 | 2 |
| 4.2.1 | 1 |

## Needs a look (online)
| # | Device | Site | Type | Agent version | Why it ranks here |
|---|---|---|---|---|---|
| 1 | NWL-SRV02 | Northwind Legal | Server | 4.2.1 | 2 versions behind the newest seen |
| 2 | NWL-WS07 | Northwind Legal | Workstation | none | Online but no agent version reported |

## Next steps
| # | Step | Kind | Component | Needs |
|---|---|---|---|---|
| 1 | Run a direct health check on NWL-SRV02 | Diagnose | Agent Health Direct-Check — in your account | Your yes, a free UDF named |

---
**Coverage:** Agent Coverage and Health v0.1.0 (alpha) · 9 of 9 devices read · newest version seen 4.4.2, not the latest release · agent health only: coverage against the network is not available through the public API""",
)
