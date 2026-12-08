SPEC = dict(
    name="itglue-configuration-hygiene", title="Configuration Hygiene", acts=False, script="config_hygiene.py", execution="read only",
    type="IT Glue Skill", product="IT Glue and Datto RMM",
    compat="Requires the IT Glue connector (itglue-mcp tool set) and the Datto RMM connector (drmm v0.4.0 tool set). Python 3 for scripts/config_hygiene.py.",
    question="Which IT Glue configurations are wrong, duplicated or missing identifiers?",
    desc=("Read-only hygiene check of IT Glue configurations for one organisation or the account, matched against Datto RMM. Opens with a start-up note (version, expected wait). Finds configurations with no serial and no MAC, duplicates on serial or MAC, an archived or unknown status while the matching Datto RMM device is still online, and no location or contact, linking each to its Datto RMM device by MAC or serial, with a bundled script doing all matching and counting. "
          "Use this whenever the user asks which configurations are wrong, duplicated, missing serials or MAC addresses, archived but still online, or for a configuration clean-up list. For devices in Datto RMM with no configuration at all, use weekly-system-alignment."),
    starting="reading configurations for [organisation | all] and matching them with Datto RMM devices. Expect [a minute | several minutes]. This Skill only reads.",
    params=[["`scope`", "required", "One organisation, a list, or all active ones. Ask if missing."], ["`require_identifier_types`", "computers and servers", "Configuration types that must carry a serial or a MAC."], ["`bad_statuses`", "archived, unknown, inactive, retired", "Statuses that should not still show as online in Datto RMM."], ["`max_lookups`", "200", "Datto RMM MAC lookups per run (one call each). The rest are reported as not matched."], ["`timezone`", "the user's", "UTC if unknown, and say so."], ["`html`", "off", "On when the message contains the word `html`."]],
    tools=[["Organisations", "`list_organizations`", "Resolve the scope."], ["Configurations", "`list_configurations_by_org`, `list_configuration_statuses`, `list_configuration_types`", "Serial, MAC, status, type, location, contact."], ["Devices", "`list_devices`, `get_device_by_mac`", "Datto RMM match by MAC or serial. One call per MAC lookup; capped by `max_lookups`."]],
    gather=["**Resolve the scope** and the Datto RMM site that belongs to each organisation, if the mapping is known. If not, say matching is by MAC and serial only.", "**Read configurations** per organisation in pages. Keep type, status, serial, MACs, location, contact.", "**Read Datto RMM devices** for the matching sites (online flag, serial, MACs). Use MAC lookups only for configurations that have a MAC and no match, up to `max_lookups`.", "**Run the script:** `python3 scripts/config_hygiene.py`. Use its output as written."],
    rules=["**Never show passwords or secrets**, and never read password records. Configurations only.", "**Matching is by serial and MAC only.** Never match on name. Say how many configurations could not be matched and why (no identifier, lookup cap)."],
    reasoning=["Issues, in the order the script lists them: archived or unknown status while the Datto RMM device is online; duplicates on serial or MAC within an organisation; missing identifier on a type that needs one; no location; no contact.", "The reuse is Weekly System Alignment's matching rules for devices and configurations, not new matching logic.", "A required identifier depends on type. The default list is computers and servers; the user can change it. Open question: required fields per type."],
    output="""```markdown
# Configuration Hygiene: [scope]
**[date time tz]** · [n configurations, n Datto RMM devices used for matching]

## [🔴|🟠|🟢] [Verdict: n issues across n organisations; n archived configurations still online]
[One or two sentences, numbers in **bold**.]

## By issue
| Issue | Count |
|---|---|

## By organisation
| Organisation | Issues |
|---|---|

## Fix first
| # | Organisation | Configuration | Type | Issue | Detail |
|---|---|---|---|---|---|

---
**Coverage:** Configuration Hygiene v0.1.0 (alpha) · [n configurations read] · matched by serial and MAC only · [n lookups of cap] · required identifiers: [types] · [non-default parameters]
```

Rules: serials and MACs are shown only when the user asks for them; otherwise say "has a MAC". When `html` is on, deliver the same content as a styled page.""",
    handoffs=["Devices with no configuration → `weekly-system-alignment`.", "Documentation counts per customer → `itglue-documentation-coverage-league`.", "One device → `drmm-device-quick-look`."],
    quit="the connector cannot be reached; the scope cannot be resolved; or a tool times out twice on the same call (then report what was read).",
    changelog="Missing identifiers, duplicates, archived-but-online, missing location and contact.",
    does="Finds configurations with missing serial or MAC, duplicates, an archived status while the device is still online, and missing location or contact.",
    never=["Match on name", "Show passwords or secrets"],
    ask=["`itglue-configuration-hygiene \"Northwind Legal\"`", "`itglue-configuration-hygiene \"all active organisations\"`", "Add `html` for a styled page."],
    gaps=["**MAC lookups are one call each.** Open question: how many per run are acceptable. Default cap 200.", "**Required fields per type** are open. Default: computers and servers need a serial or a MAC.", "**The organisation to Datto RMM site mapping** may be missing; then matching is by MAC and serial across the account.", "**Reading only.** Fixing a configuration is a later, gated Skill."],
    example="""```
Configuration Hygiene v0.1.0 · last updated 29 Oct 2026 · read only · IT Glue and Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading configurations for Northwind Legal and matching them with Datto RMM devices. Expect a minute. This Skill only reads.
Tip: say "itglue-configuration-hygiene readme" for the full guide and all parameters.
```

# Configuration Hygiene: Northwind Legal
**29 Oct 2026 16:55 UTC** · 64 configurations, 52 Datto RMM devices used for matching

## 🟠 Eleven issues, two archived configurations still online
## By issue
| Issue | Count |
|---|---|
| Archived but still online | 2 |
| Duplicate | 3 |
| Missing identifier | 4 |
| No location | 2 |

---
**Coverage:** Configuration Hygiene v0.1.0 (alpha) · 64 configurations read · matched by serial and MAC only · 12 of 200 lookups""",
)
