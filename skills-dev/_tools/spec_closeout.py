SPEC = dict(
    name="trifecta-close-out-sweep", title="Close-out Sweep", acts=True, no_path=True, script="close_out.py",
    type="Trifecta Skill", mode="reads first, writes only after your yes", product="Datto RMM and Autotask",
    execution="read and write — every write needs the user's explicit yes to the exact list",
    compat="Requires the Datto RMM connector (drmm v0.4.0 tool set, with resolve_alert) and the Autotask connector (search_tickets, get_ticket, create_ticket_note). Python 3 for scripts/close_out.py.",
    question="Which alerts and tickets can I close right now, with proof?",
    desc=("Finds the open Datto RMM alerts whose condition is already over - the device is back online, the patch is installed, the metric has recovered - links each to the Autotask ticket raised from it, groups them by cause, and, only after the user approves the exact list, resolves the alerts and adds a proof note to each open ticket. "
          "Opens with a start-up note (version, expected wait). Which alerts have proof comes from a bundled script, not from judgement. In this version it resolves alerts and adds ticket notes; closing the ticket itself waits for the Autotask team. Use this whenever the user asks which alerts can be closed, to clean up alerts whose problem has gone, which tickets can be closed together, or to close out alerts and tickets after an outage. For why one alert fired, use drmm-device-quick-look."),
    starting="reading open alerts for [scope], checking whether each condition is over and finding the tickets. Expect [a few | several] minutes. Nothing is resolved or written unless you approve the list.",
    params=[["`scope`", "required", "The account, a site or a list of sites. Ask if missing."], ["`batch_cap`", "20", "Items per approved batch. More proof-backed items wait for the next batch."], ["`alert_age_days`", "none", "Only consider alerts open longer than this."], ["`timezone`", "the user's", "UTC if unknown, and say so."], ["`html`", "off", "On when the message contains the word `html`."]],
    tools=[["Open alerts", "`list_alerts` `status: \"open\"`, `account_wide: true` or `site_uid` (max 50 per page)", "Monitor type, device, time. Resolved alerts are capped at 50 per device; coverage says so."], ["Device state", "`get_device`", "Online flag now."], ["Patches", "`list_patches`", "Whether the patch in a patch alert is installed."], ["Recovered metric", "`list_alerts` `status: \"resolved\"`, `device_uid`; `get_device_audit`", "Evidence a metric has recovered (for example free space back above the threshold)."], ["Tickets", "`search_tickets`, `get_ticket`", "The ticket raised from the alert, and whether it is open."], ["Write: alert", "`resolve_alert`", "Only after the list is approved."], ["Write: ticket note", "`create_ticket_note`", "Only after the list is approved. Never changes status."]],
    gather=["**Resolve the scope** and read open alerts in pages. Record the cap.", "**For each alert gather the proof the script needs:** the device's online flag now; for a patch alert whether the patch is installed; for a metric alert whether the reading has recovered. Leave a value null when it was not read; the script then keeps the alert open.", "**Find the ticket** raised from each alert in Autotask (search by the alert's device and time, then confirm in the ticket text). If none is found, the item is alert-only.", "**Run the script:** `python3 scripts/close_out.py`. Its `batch` is the proposed list; its `keep` list stays open with the reason."],
    rules=["**Resolving an alert is a write the Troubleshooter never makes.** This Skill is the only one that does, and only through the approval below."],
    reasoning=["**Condition over, by alert type** (set by the script): an offline alert needs the device online now; a patch alert needs the patch installed; every other type needs the metric recovered. Without that evidence the alert stays open. Alert text alone is never proof.", "Items are grouped by monitor type and site so one cause is one block in the list. The list is ordered by site, then type, then device.", "A ticket that is already closed gets no note. A device with no ticket is alert-only.", "The proof line in each ticket note is the script's line, for example \"NWL-SRV02 is online as of 15:10 UTC\". Nothing else is added.", "Resolved alerts are capped per device in the public read, so evidence of recurrence is partial. Say so in Coverage."],
    act="""## Approval and writes

1. **Show the list.** One block per cause. For each item: device, site, alert type, the proof line, the ticket (or none), and what will happen (resolve the alert; add a note to the ticket). Each item has a **checkbox, all pre-ticked**. The user can untick.
2. **The approval binds to this exact list**, its notes and the item count. Card button text names the count and the batch id: `Yes, resolve [n] alerts and add [n] ticket notes (list [batch_id])`. A click or typed yes counts only when it matches the latest list, which has not been run. Anything else is stale: say so and show the list again. Nothing is preselected for the user and the Skill never clicks for them.
3. **Write in order**, one item at a time: resolve the alert, then add the note to its ticket. Read back each result.
4. **Stop on the first failed write.** Say which item failed, which writes succeeded and which did not run. Never retry another way.
5. **Record** every item in a "Done" table: time, device, alert, ticket, resolved yes/no, note yes/no. The connectors record the user's API key, not the person who approved. Say so.
6. **Never close a ticket.** If the user asks, say it waits for the Autotask team and offer the note only.
""",
    output="""```markdown
# Close-out Sweep: [scope]
**[date time tz]** · [n open alerts read] · Coverage below

## [🔴|🟠|🟢] [Verdict: n alerts have proof they can be closed, n must stay open]
[One or two sentences, numbers in **bold**.]

## Proposed list ([n] of [n], batch [id])
| ☑ | Device | Site | Alert type | Proof | Ticket | Will do |
|---|---|---|---|---|---|---|

## Stay open
| Device | Site | Alert type | Reason |
|---|---|---|---|

## Next steps
Reply "approve" (or use the card) to resolve the ticked alerts and add the notes. Untick any item first.

## Done
[Table, or "Nothing written yet".]

---
**Coverage:** Close-out Sweep v0.1.1 (alpha) · [n alerts read, cap] · resolved alerts capped at 50 per device · tickets found [n of n] · closing tickets waits for the Autotask team · [non-default parameters]
```

Rules: action rows start with a verb; no IP or MAC addresses. When `html` is on, deliver the same content as a styled page.""",
    handoffs=["Why one alert fired → `drmm-device-quick-look`.", "Alerts without a ticket → `drmm-alert-to-psa-delivery-health`.", "Alerts that keep firing → `drmm-alert-noise-review`.", "Drift between RMM, PSA and IT Glue → `weekly-system-alignment`."],
    quit="a connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call; the user says no or does not answer; or any write fails.",
    changelog="Proof-backed alert list, approval by checkbox list, resolve plus ticket note.",
    version="0.1.1",
    date="2026-12-02",
    date_human="2 Dec 2026",
    first_release=["0.1.0", "29 Oct 2026"],
    changelog_newer=["0.1.1 (2 Dec 2026) — Tool names corrected to the drmm v0.4.0 connector: `list_open_alerts` and `list_device_resolved_alerts` are both `list_alerts` with `status`. Open-alert pages capped at 50."],
    does="Finds open alerts whose problem is already over, with proof, links each to its ticket, and after your approval resolves the alerts and adds a proof note to the tickets.",
    never=["Resolve an alert without proof the condition is over", "Close a ticket", "Write anything before you approve the exact list"],
    ask=["`trifecta-close-out-sweep \"Northwind Legal\"`", "`trifecta-close-out-sweep \"the whole account\" batch_cap 10`", "Add `html` for a styled page."],
    readme_extra="## Approving the list\n\nEvery item has a checkbox, all ticked. Untick what you want to keep open. Your yes covers this exact list; if anything changes you are asked again.\n\n",
    gaps=["**Closing tickets is not a public tool.** The Skill adds a note; closing waits for the Autotask team.", "**Resolved alerts are capped per device.** Evidence of recurrence is partial and Coverage says so.", "**The proof line is fixed to one sentence per type.** Open question: the proof wording the business wants in each ticket note.", "**A cap on items per batch** is a default of 20. Open question: the right number.", "**Finding the ticket from the alert** depends on how the integration names tickets; items without a found ticket are alert-only.", "**This is not a Quick Job.** It is a gated batch of API writes, so the Quick Job path does not apply; the approval above does."],
    example="""```
Close-out Sweep v0.1.0 · last updated 29 Oct 2026 · reads first, writes only after your yes · Datto RMM and Autotask
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading open alerts for Northwind Legal, checking whether each condition is over and finding the tickets. Expect a few minutes. Nothing is resolved or written unless you approve the list.
Tip: say "trifecta-close-out-sweep readme" for the full guide and all parameters.
```

# Close-out Sweep: Northwind Legal
**29 Oct 2026 17:10 UTC** · 14 open alerts read

## 🟠 Nine alerts have proof they can be closed, five must stay open
## Proposed list (9 of 9, batch b-31)
| ☑ | Device | Site | Alert type | Proof | Ticket | Will do |
|---|---|---|---|---|---|---|
| ☑ | NWL-SRV02 | Northwind Legal | Offline | NWL-SRV02 is online as of 17:08 UTC | T20261029.0012 | Resolve alert; add note |
| ☑ | NWL-WS07 | Northwind Legal | Patch | The patch is installed on NWL-WS07 as of 17:08 UTC | none | Resolve alert |

---
**Coverage:** Close-out Sweep v0.1.1 (alpha) · 14 alerts read (cap 100) · resolved alerts capped at 50 per device · tickets found 6 of 9 · closing tickets waits for the Autotask team""",
)
