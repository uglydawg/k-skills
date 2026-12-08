SPEC = dict(
    name="itglue-documentation-coverage-league", title="Documentation Coverage League", acts=False, script="doc_league.py", execution="read only",
    type="IT Glue Skill", product="IT Glue",
    compat="Requires the IT Glue connector (itglue-mcp tool set). Python 3 for scripts/doc_league.py.",
    question="Which customers have the most documentation, which have none, and which have nothing updated in a year?",
    desc=("Read-only league table of documentation across the organisations in an IT Glue account. Opens with a start-up note (version, expected wait). Counts documents and configurations per organisation with the date of the newest update, ranks organisations, lists those with no documentation and those with nothing updated for 12 months, and names the first gaps to fix for the weakest, with a bundled script doing all counting across every organisation. "
          "States how many organisations were read and says so when the read is partial. Use this whenever the user asks which customers have the least or most documentation, who has no documentation, which documentation is out of date, or for a documentation coverage report. For one organisation's hygiene in depth, use itglue-hygiene-check."),
    starting="reading documents and configurations for [n | all] organisations. Expect [a few | several] minutes. This Skill only reads.",
    params=[["`scope`", "all active organisations", "All active organisations, or the ones the user names."], ["`stale_months`", "12", "Nothing updated for this long counts as stale."], ["`include_inactive`", "off", "Include inactive organisations."], ["`max_orgs`", "all", "Cap on organisations read per run; the report says how many were left."], ["`timezone`", "the user's", "UTC if unknown, and say so."], ["`html`", "off", "On when the message contains the word `html`."]],
    tools=[["Organisations", "`list_organizations`", "Page through. Keep name, id and whether active."], ["Documents", "`list_documents` (per organisation)", "Count and newest update date. Page size capped so results stay under about 50 KB."], ["Configurations", "`list_configurations_by_org`", "Count and newest update date."]],
    gather=["**List organisations** (active only unless `include_inactive`). Record the total.", "**Per organisation** read documents and configurations: count and newest update date. Read in pages; if an organisation's read is capped or times out, mark it incomplete.", "**Run the script:** `python3 scripts/doc_league.py`. Use its output as written."],
    rules=["**Coverage line is mandatory.** Print organisations read of organisations in scope, and list the incomplete ones. Never rank incomplete organisations as if complete.", "**Counts are not quality.** More documents is not better documentation. Say \"most documents and configurations\", not \"best documented\"."],
    reasoning=["**Most** is documents plus configurations, ranked by the script. **None** is zero of both. **Stale** is something exists but the newest update is older than `stale_months`, or no update date.", "The first gaps to fix for the weakest organisations are named in plain words from what is missing (no documents, no configurations, nothing updated). Do not invent categories the data does not show.", "An organisation with a partial read is listed apart, with what was read."],
    output="""```markdown
# Documentation Coverage League: [scope]
**[date time tz]** · [n of n organisations read] · stale means nothing updated in [n] months

## [🔴|🟠|🟢] [Verdict: n organisations have no documentation, n have nothing updated in 12 months]
[One or two sentences, numbers in **bold**.]

## Most documentation
| # | Organisation | Documents | Configurations | Newest update |
|---|---|---|---|---|

## None
| Organisation |
|---|

## Nothing updated in [n] months
| Organisation | Documents | Configurations | Newest update | Age (days) |
|---|---|---|---|---|

## First gaps to fix
| Organisation | Gap |
|---|---|

## Partial reads
[Organisations whose read was capped or timed out.]

---
**Coverage:** Documentation Coverage League v0.1.0 (alpha) · [n of n] organisations read · [n] partial · active only [yes/no] · counts, not quality · [non-default parameters]
```

Rules: no document contents, passwords or secrets. When `html` is on, deliver the same content as a styled page.""",
    handoffs=["One organisation in depth → `itglue-hygiene-check`.", "Configurations that are wrong or duplicated → `itglue-configuration-hygiene`.", "Devices in Datto RMM with no configuration → `weekly-system-alignment`."],
    quit="the connector cannot be reached; no organisations are returned; or a tool times out twice on the same call (then rank what was read and say so).",
    changelog="Account-wide league: most, none, stale, with a coverage line.",
    does="Counts documents and configurations for every organisation, ranks them, and lists the ones with none and the ones with nothing updated for a year.",
    never=["Read or show document contents, passwords or secrets", "Call a count \"quality\""],
    ask=["`itglue-documentation-coverage-league`", "`itglue-documentation-coverage-league stale_months 6`", "Add `html` for a styled page."],
    gaps=["**Which organisations count** (active only?) is open from the scope. Default: active only, switchable.", "**Page and time budget across all organisations.** A large account may not finish in one run; the Skill reads what it can, marks the rest partial and prints the coverage line.", "**Counts, not quality.** Nothing here judges whether a document is any good.", "**Documents list size.** Page size is capped to stay under about 50 KB per tool result."],
    example="""```
Documentation Coverage League v0.1.0 · last updated 29 Oct 2026 · read only · IT Glue
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading documents and configurations for all organisations. Expect several minutes. This Skill only reads.
Tip: say "itglue-documentation-coverage-league readme" for the full guide and all parameters.
```

# Documentation Coverage League: all active organisations
**29 Oct 2026 16:40 UTC** · 41 of 41 organisations read · stale means nothing updated in 12 months

## 🟠 Four organisations have no documentation, nine have nothing updated in 12 months
**Northwind Legal** has the most: **212** documents and configurations.

---
**Coverage:** Documentation Coverage League v0.1.0 (alpha) · 41 of 41 organisations read · 0 partial · active only · counts, not quality""",
)
