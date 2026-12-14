SPEC = dict(
    name="autotask-stale-and-waiting-ticket-sweep", title="Stale and Waiting Ticket Sweep", quarter="q4-2026", acts=False, script="stale_rank.py",
    execution="read only — drafts nudges for a technician to post",
    type="Autotask Skill", product="Autotask",
    compat="Requires the Autotask connector (the public Autotask tool set: search_tickets, get_ticket, query_entity, describe_entity). Python 3 for scripts/stale_rank.py.",
    question="Which tickets have gone quiet, and who needs a nudge?",
    desc=("Finds open Autotask tickets that have gone quiet, ranks them, and drafts one short nudge per ticket for a technician to post. "
          "Opens with a start-up note (version, expected wait). Separates tickets where the customer is waiting on us, unassigned tickets, overdue tickets, tickets waiting on a vendor, tickets waiting on a customer, and tickets whose owner has gone silent. The days and the ranking come from a bundled script, not from the model. "
          "In this version it drafts only: the public note tool cannot choose between an internal and a customer-facing note, so a technician posts each draft. Use this whenever the user asks which tickets have gone quiet, are stale, waiting on a customer or a vendor, have no owner, what to nudge, or for a clean-up of the queue backlog. For team load and unowned urgent tickets right now, use morning-standup."),
    starting="reading the open tickets for [scope] and when each was last touched. Expect [a minute | a few minutes]. This Skill drafts nudges; it posts nothing.",
    params=[
        ["`scope`", "required", "A company, a queue, a technician, or all open tickets. Ask if missing."],
        ["`quiet_days`", "3", "Days without activity before an owned or unassigned ticket counts as quiet."],
        ["`waiting_days`", "2", "Days without activity before a ticket waiting on a customer or vendor counts as quiet."],
        ["`closed_statuses`", "the built-in Complete status", "Statuses taken as closed. The picklist carries no closed flag, so every other status is taken as open. Coverage lists any other status whose label says complete, closed, resolved or cancelled (for example \"Complete-Pending User\") as left open, so the reader can say otherwise."],
        ["`max_tickets`", "300", "Open tickets read per run. When the cap is reached, Coverage says so."],
        ["`waiting_customer_words`, `waiting_vendor_words`", "built-in lists", "Words matched in the status label to recognise waiting statuses. Statuses are per account; the Skill shows which it matched."],
        ["`customer_replied_words`", "built-in list", "Words matched in the status label for a status that means the customer has replied (for example \"Customer Replied\"). Such a ticket counts as a customer waiting on us and is checked before the waiting-on-customer words."],
        ["`timezone`", "the user's", "A time zone the user names anywhere in the request, even as a fallback (\"use America/New_York if a time zone is needed\"), is used for every displayed time. The report header always shows a date and time, so a zone is always needed: never say that none was needed. Otherwise UTC, and say so. Pass it to the script as `params.timezone`: the script prints `coverage.as_of` already converted, and the header uses that string as is. Do not convert it yourself. Other times shown in the report are converted to the same zone."],
        ["`html`", "off", "On when the message contains the word `html`."],
    ],
    tools=[
        ["Find tickets", "`search_tickets`, `query_entity` (Tickets)", "Open tickets for the scope, with status, owner, priority, due date and last activity. Page through `nextPage`; at most 100 per page."],
        ["Ticket field names", "`query_entity`, `search_tickets`, `count_entities` filters and `fields`", "Use these exact names on Tickets; any other spelling fails with `UNKNOWN_FIELD`. Created: `createDate` (not `createdDate`). Last activity: `lastActivityDate`. Due: `dueDateTime`. Completed: `completedDate`. Also `ticketNumber`, `title`, `status`, `priority`, `companyID`, `contactID`, `configurationItemID`, `assignedResourceID`, `queueID`, `issueType`, `subIssueType`. Unsure of a name: read it from `describe_entity` (Tickets) before the first query."],
        ["Statuses and priorities", "`describe_entity` (Tickets)", "Per account. Read them every run; the script needs the priority order and the waiting status labels."],
        ["Last note", "`query_entity` (TicketNotes)", "Only for tickets the script lists, to see who spoke last (customer, technician or system) and what was said. Request at most 25."],
        ["One ticket", "`get_ticket`", "When the user asks about a single ticket."],
    ],
    gather=[
        "**Resolve the scope** and read the account's status and priority picklists. Show which statuses were taken as waiting on a customer and on a vendor. Take the `closed_statuses` as complete (`is_complete`) and every other status as open; name in Coverage any open status whose label looks closed.",
        "**Read the open tickets** for the scope in pages up to `max_tickets`. Record whether the cap was reached.",
        "**Read the last note** of each ticket that is already quiet by last activity, to see who spoke last. Mark it unknown when it was not read.",
        "**Run the script:** `python3 scripts/stale_rank.py` with the tickets and the parameters. Use its kinds, days and ranking as written.",
        "**Draft the nudges** for the ranked tickets, as described under Drafts.",
    ],
    rules=[
        "**Drafts only.** Nothing is posted, nothing is changed. A technician copies each draft into the ticket.",
        "**Mark the audience.** Every draft says who it is for (the customer, the vendor, the owner or the queue) and that the technician chooses internal or customer-facing when posting.",
        "**Never invent facts in a draft.** Use only what the ticket and its last note say. No promises, dates or causes that are not in the data.",
        "**Names and statuses are the account's own.** Show a status as the account labels it.",
    ],
    reasoning=[
        "Kinds, in the order the script ranks them: the customer is waiting on us (the customer spoke last and nobody replied), unassigned, overdue, waiting on a vendor, waiting on a customer, owner silent. Within a kind, higher priority first, then the longest silence.",
        "Days quiet are counted from the last activity the ticket records, by the script. Never count days in your head.",
        "A ticket waiting on a customer is quiet after `waiting_days` of silence; every other kind after `quiet_days`. A ticket past its due date is listed once it has been quiet a day.",
        "Counts per kind, owner and company come from the script. The owner view shows where the silence sits; it is not a performance measure, and the Skill says so once.",
    ],
    act="""## Drafts

For each ranked ticket write one nudge of two to four sentences:
- Start with the ticket number and a plain reason it is being raised.
- Say the one thing needed: a reply, an update, an owner.
- Quote at most a short phrase of the last note, never more.
- End with the audience line: "For: [the customer | the vendor | the owner | the queue]. Post as: choose internal or customer-facing."

Group the drafts by audience so the technician can work through them in one pass.
""",
    output="""```markdown
# Stale and Waiting Ticket Sweep: [scope]
**[date time tz]** · [n open tickets read] · Coverage below

## [🔴|🟠|🟢] [Verdict: n tickets have gone quiet; n have a customer waiting on us]
[One or two sentences, numbers in **bold**.]

## Quiet tickets
| # | Ticket | Company | Status | Priority | Owner | Days quiet | Kind | Nudge goes to |
|---|---|---|---|---|---|---|---|---|

## Where the silence sits
| Owner | Quiet tickets |
|---|---|

## Drafts (for a technician to post)
**[Ticket number]** — [draft]
*For: [audience]. Post as: choose internal or customer-facing.*

## Next steps
| # | Step | Kind | Needs |
|---|---|---|---|

---
**Coverage:** Stale and Waiting Ticket Sweep v0.1.0 (alpha) · [n open tickets read, cap] · quiet after [n] days ([n] when waiting) · statuses taken as waiting: [list] · drafts only, nothing posted · [non-default parameters]
```

Rules: action rows start with a verb; no draft longer than four sentences. When `html` is on, deliver the same content as a styled page.""",
    handoffs=[
        "Team load, unowned urgent tickets and SLA now → `morning-standup`.",
        "Everything about one ticket → `autotask-briefing`.",
        "Change an owner or status → `autotask-guarded-changes`.",
        "Alerts with no ticket → `drmm-alert-to-psa-delivery-health`.",
    ],
    quit="the Autotask connector cannot be reached; the scope cannot be resolved; the picklists cannot be read; or a tool times out twice on the same call.",
    changelog="Quiet-ticket ranking by kind, days and priority, with drafted nudges grouped by audience.",
    quit_before="**Empty scope.** When the scope returns 0 tickets, stop reading. Run the script once with an empty ticket list and `params.timezone`, only to get `coverage.as_of` for the header; it ranks nothing. Say the scope appears empty, give the counts that show it (open tickets, and all tickets for the company), and give no verdict colour. Ask whether the company name is the one meant. A scope that has tickets but none open is not empty: report it as nothing open.",
    changelog_newer=["Unreleased (7 Dec 2026) — Fixes from the 4 Dec live test. \"Customer Replied\" counts as a customer waiting on us, closed statuses are named and reported, an empty scope has its own rule, and ticket field names are listed. The script prints the header time in the chosen zone. Not yet released."],
    does="Finds open tickets that have gone quiet, ranks them, and drafts a short nudge for each so a technician can post it. It posts and changes nothing.",
    never=["Post a note or change a ticket", "Count days or tickets itself", "Write anything into a draft that the ticket does not say"],
    ask=["`autotask-stale-and-waiting-ticket-sweep \"Northwind Legal\"`", "`autotask-stale-and-waiting-ticket-sweep \"Service Desk queue\" quiet_days 5`", "`autotask-stale-and-waiting-ticket-sweep \"all open tickets\" max_tickets 500`", "Add `html` for a styled page."],
    readme_extra="## Why drafts only\n\nThe public note tool cannot choose between an internal and a customer-facing note. Until it can, you copy each draft into the ticket and choose yourself.\n\n",
    gaps=[
        "**Notes cannot be posted by this Skill.** The public note tool cannot choose internal or customer-facing. This changes when it can; the Skill then gains a gated post.",
        "**Status names are per account.** Waiting statuses are recognised by words in the label. The Skill shows which statuses it matched; add words with the parameters when it misses one.",
        "**Last activity is what the ticket records.** A note, a status change or a time entry all count, so a ticket can look active without a reply to the customer.",
        "**Who spoke last needs the last note.** When it could not be read, the kind falls back to the status and owner, and Coverage says how many.",
        "**The read cap.** Above `max_tickets` the list is partial and Coverage says so; the ranking is then only over what was read.",
        "**Business hours are not modelled.** Days are calendar days. Open question: whether the business wants working-day counting.",
    ],
    example="""```
Stale and Waiting Ticket Sweep v0.1.0 · last updated 29 Oct 2026 · read only · Autotask
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the open tickets for Northwind Legal and when each was last touched. Expect a minute. This Skill drafts nudges; it posts nothing.
Tip: say "autotask-stale-and-waiting-ticket-sweep readme" for the full guide and all parameters.
```

# Stale and Waiting Ticket Sweep: Northwind Legal
**29 Oct 2026 17:50 UTC** · 24 open tickets read

## 🟠 Five tickets have gone quiet, one has a customer waiting on us
**T20261024.0007** has had no reply for 5 days since the customer wrote.

## Quiet tickets
| # | Ticket | Company | Status | Priority | Owner | Days quiet | Kind | Nudge goes to |
|---|---|---|---|---|---|---|---|---|
| 1 | T20261024.0007 | Northwind Legal | In Progress | High | Dana | 5.0 | Customer waiting on us | Dana |
| 2 | T20261022.0003 | Northwind Legal | New | Medium | none | 7.0 | Unassigned | the queue |

## Drafts (for a technician to post)
**T20261024.0007** — Hi Dana, the customer wrote on 24 Oct asking whether the printer fix is done and has not had a reply. Can you update the ticket today?
*For: Dana. Post as: choose internal or customer-facing.*

---
**Coverage:** Stale and Waiting Ticket Sweep v0.1.0 (alpha) · 24 open tickets read, cap 300 not reached · quiet after 3 days (2 when waiting) · statuses taken as waiting: Waiting Customer, Waiting Vendor · drafts only, nothing posted""",
)
