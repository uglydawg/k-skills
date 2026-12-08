SPEC = dict(
    name="autotask-ticket-triage-and-routing", title="Ticket Triage and Routing", quarter="q4-2026", acts=False, script="triage_rank.py",
    execution="read only — proposals go to autotask-guarded-changes",
    type="Autotask Skill", product="Autotask",
    compat="Requires the Autotask connector (the public Autotask tool set: search_tickets, get_ticket, query_entity, get_entity, describe_entity). Python 3 for scripts/triage_rank.py. Optional: the Datto RMM connector to read whether the linked device is online.",
    question="A new ticket arrives. What is it, how urgent, and who should take it?",
    desc=("Reads a new Autotask ticket, the company's earlier tickets and the linked device, and proposes the queue, issue type, sub-issue type, owner and priority from how the same company's similar tickets were handled before, with the tickets it learned from shown. "
          "Opens with a start-up note (version, expected wait). Matching and counting come from a bundled script; the account's own picklists are read first, so labels are never guessed. It only proposes: applying a change goes through autotask-guarded-changes, which shows the exact update and waits for the user's yes. "
          "Use this whenever the user asks to triage a ticket, who should take it, what queue or priority it should have, what to do first on a new ticket, or to work through the unassigned new tickets. For a briefing on one ticket, use autotask-briefing."),
    starting="reading [ticket | the new tickets in queue], the company's earlier tickets and the account's picklists. Expect [a minute | a few minutes]. This Skill only proposes; nothing is changed.",
    params=[
        ["`ticket`", "required", "A ticket number (T…), a numeric id, or \"new\" for unassigned new tickets. Ask if missing."],
        ["`max_tickets`", "10", "New tickets triaged in one run when `ticket` is \"new\"."],
        ["`history_days`", "180", "How far back the company's earlier tickets are read."],
        ["`escalate_at`", "2", "Urgency signals needed before the script proposes one priority step up."],
        ["`urgent_words`", "built-in short list", "Words that point to an outage or a security event. Extra words are added, none are hidden."],
        ["`timezone`", "the user's", "A time zone the user names anywhere in the request, even as a fallback (\"use America/New_York if a time zone is needed\"), is used for every displayed time. The report header always shows a date and time, so a zone is always needed: never say that none was needed. Otherwise UTC, and say so. Pass it to the script as `params.timezone`: the script prints `coverage.as_of` already converted, and the header uses that string as is. Do not convert it yourself. Other times shown in the report are converted to the same zone."],
        ["`html`", "off", "On when the message contains the word `html`."],
    ],
    tools=[
        ["Find the ticket", "`search_tickets`, `get_ticket`", "A T… number is searched first, then read by id."],
        ["Picklists", "`describe_entity` (Tickets)", "Queues, priorities, statuses, issue types and sub-issue types are per account. Read them every run; use ids for any later write, labels for the reader."],
        ["Earlier tickets", "`query_entity` (Tickets)", "Same company, within `history_days`. Request only the fields the script needs; page through `nextPage`; request at most 100 per page."],
        ["Ticket field names", "`query_entity`, `search_tickets`, `count_entities` filters and `fields`", "Use these exact names on Tickets; any other spelling fails with `UNKNOWN_FIELD`. Created: `createDate` (not `createdDate`). Last activity: `lastActivityDate`. Due: `dueDateTime`. Completed: `completedDate`. Also `ticketNumber`, `title`, `status`, `priority`, `companyID`, `contactID`, `configurationItemID`, `assignedResourceID`, `queueID`, `issueType`, `subIssueType`. Unsure of a name: read it from `describe_entity` (Tickets) before the first query."],
        ["Linked device", "`get_entity` (ConfigurationItems)", "Name and active flag. Read the device's online flag in Datto RMM only when that connector is present."],
        ["Notes and resolutions", "`query_entity` (TicketNotes)", "Only for the few similar resolved tickets the script names, to quote how they were fixed."],
    ],
    gather=[
        "**Find the ticket or tickets.** For \"new\", take unassigned tickets in the New status, oldest first, up to `max_tickets`.",
        "**Read the account's picklists** with `describe_entity` and keep the priority labels in order, highest first.",
        "**Read the company's earlier tickets** within `history_days`: number, title, queue, issue type, sub-issue type, owner, whether open, linked device. Record any cap that was reached.",
        "**Read the linked device** when the ticket has one. If the Datto RMM connector is present, read whether the device is online.",
        "**Run the script:** `python3 scripts/triage_rank.py` with the tickets, the history and the parameters. Use its proposals as written.",
        "**Quote the fix.** For each proposal, read the resolution of at most three similar resolved tickets the script names and state how they were fixed. Do not write a step the history does not show.",
    ],
    rules=[
        "**Only the company's own history.** Similar tickets come from the same company. Another customer's tickets never inform a proposal.",
        "**Never write.** Not a field, not a note. The proposal ends with the hand-over to `autotask-guarded-changes`.",
        "**No proposal without support.** When fewer than two similar resolved tickets agree, say \"not enough history\" for that field and leave it to the technician.",
    ],
    reasoning=[
        "A proposal is the value that most similar resolved tickets at this company ended up with, with the count shown as \"3 of 4\". Similarity is measured by the script from title and description words, or the same linked device.",
        "Confidence is set by the script: high needs three or more similar resolved tickets with 70% or more agreeing on every proposed field; medium needs two and 60%; otherwise low.",
        "The priority is raised one step only when the script finds the signals it lists: outage or security words, the linked device offline, two or more open tickets on the same device, or a due date within 24 hours. Show the signals. Never raise further than one step.",
        "The first step comes from how the similar resolved tickets were fixed, quoted with their numbers. If none has a resolution, say so.",
        "Show current and proposed side by side, so a technician can see at once whether anything needs to change.",
    ],
    output="""```markdown
# Ticket Triage and Routing: [ticket number or "new tickets"]
**[date time tz]** · [n tickets, n earlier tickets read] · Coverage below

## [🔴|🟠|🟢] [Verdict: n of n tickets have a proposal worth applying, n need a decision from you]
[One or two sentences, numbers in **bold**.]

## Proposals
| Ticket | Field | Now | Proposed | Based on | Confidence |
|---|---|---|---|---|---|

## Urgency signals
| Ticket | Signal |
|---|---|

## First step (from earlier tickets)
| Ticket | Likely first step | Taken from |
|---|---|---|

## Next steps
| # | Step | Kind | Needs |
|---|---|---|---|

**To apply:** reply "apply 1". `autotask-guarded-changes` will show the exact update and wait for your yes.

---
**Coverage:** Ticket Triage and Routing v0.1.0 (alpha) · [n tickets] · [n earlier tickets, window, cap] · picklists read [date] · proposes only · [non-default parameters]
```

Rules: action rows start with a verb; no field is proposed without its support count; no customer data from another company. When `html` is on, deliver the same content as a styled page.""",
    handoffs=[
        "Apply a proposal → `autotask-guarded-changes`.",
        "Everything about one ticket → `autotask-briefing`.",
        "Why the linked device is alerting → `drmm-device-quick-look`.",
        "Tickets that have gone quiet → `autotask-stale-and-waiting-ticket-sweep`.",
    ],
    quit="the Autotask connector cannot be reached; the ticket cannot be found or is ambiguous; the picklists cannot be read; a tool times out twice on the same call; or the company has no earlier tickets (say so, and propose nothing).",
    changelog="Proposals for queue, issue type, sub-issue type, owner and priority from the company's own history, with the tickets shown.",
    does="Looks at a new ticket and the same company's earlier tickets, and proposes the queue, issue type, owner and priority that fit, showing which earlier tickets it learned from and how they were fixed. It never changes the ticket.",
    never=["Change a ticket or add a note", "Use another customer's tickets", "Propose a value that the company's history does not support"],
    ask=["`autotask-ticket-triage-and-routing T20261029.0012`", "`autotask-ticket-triage-and-routing new max_tickets 5`", "`autotask-ticket-triage-and-routing 48211 escalate_at 3`", "Add `html` for a styled page."],
    readme_extra="## About the proposals\n\nEvery proposal says how many earlier tickets back it (\"3 of 4\"). With fewer than two, the Skill says there is not enough history and proposes nothing for that field.\n\n## Applying\n\nThis Skill changes nothing. Reply \"apply\" and `autotask-guarded-changes` shows the exact update, old value to new, and waits for your yes.\n\n",
    gaps=[
        "**Picklists differ per account.** Every run reads them first; a picklist that cannot be read ends the run.",
        "**Similarity is by words.** The script compares title and description words and the linked device. A ticket described in different words from earlier ones finds less history.",
        "**A new customer has no history.** The Skill says so and proposes nothing rather than borrowing from other customers.",
        "**Owner proposals ignore workload and leave.** Only who fixed similar tickets is known. Open question: whether to read open ticket counts per owner.",
        "**The urgency word list is short on purpose** and adds only a priority step, never a jump. Open question: the list the business wants as default.",
        "**Writes go through `autotask-guarded-changes`.** This Skill does not apply anything.",
    ],
    example="""```
Ticket Triage and Routing v0.1.0 · last updated 29 Oct 2026 · read only · Autotask
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading T20261029.0012, the company's earlier tickets and the account's picklists. Expect a minute. This Skill only proposes; nothing is changed.
Tip: say "autotask-ticket-triage-and-routing readme" for the full guide and all parameters.
```

# Ticket Triage and Routing: T20261029.0012
**29 Oct 2026 17:40 UTC** · 1 ticket, 86 earlier tickets read

## 🟠 One ticket has a proposal worth applying
**Northwind Legal** reports the file server down. Four earlier tickets about the same server were handled the same way, and the server is offline in Datto RMM.

## Proposals
| Ticket | Field | Now | Proposed | Based on | Confidence |
|---|---|---|---|---|---|
| T20261029.0012 | Queue | Triage | Server Support | 4 of 4 | high |
| T20261029.0012 | Issue type | none | Server | 4 of 4 | high |
| T20261029.0012 | Priority | Medium | High | 2 signals | n/a |

## Urgency signals
| Ticket | Signal |
|---|---|
| T20261029.0012 | Words that point to an outage or security event: down |
| T20261029.0012 | The linked device is offline in Datto RMM |

---
**Coverage:** Ticket Triage and Routing v0.1.0 (alpha) · 1 ticket · 86 earlier tickets, 180 days, no cap reached · picklists read 29 Oct 2026 · proposes only""",
)
