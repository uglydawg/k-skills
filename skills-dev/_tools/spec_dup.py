SPEC = dict(
    name="autotask-repeat-contact-and-duplicate-ticket-finder", title="Repeat Contact and Duplicate Ticket Finder", quarter="q4-2026", acts=False, script="dup_find.py",
    execution="read only — proposes merges, never merges",
    type="Autotask Skill", product="Autotask",
    compat="Requires the Autotask connector (the public Autotask tool set: query_entity, get_ticket, describe_entity). Python 3 for scripts/dup_find.py.",
    question="Who keeps contacting us about the same thing, and which tickets are duplicates?",
    desc=("Finds contacts who have raised the same kind of issue three or more times in 30 days, contacts with several tickets open at once, and open tickets that look like duplicates of each other, and proposes which ticket to keep. "
          "Opens with a start-up note (version, expected wait). Grouping and counting come from a bundled script, one customer at a time, so tickets from two customers are never mixed. Merging is not a public tool, so it proposes only: a technician merges in Autotask. "
          "Use this whenever the user asks who keeps raising the same problem, which tickets are duplicates, who has several tickets open, repeat callers, or for a duplicate clean-up of the queue. For the cause behind a recurring problem across customers, use the Trifecta Recurring Problem Finder when it is available."),
    starting="reading the tickets for [scope] from the last [n] days and grouping them by contact and by wording. Expect [a minute | a few minutes]. This Skill proposes only; nothing is merged.",
    params=[
        ["`scope`", "required", "A company, a list of companies, or all. Ask if missing."],
        ["`window_days`", "30", "How far back repeat contacts are looked for."],
        ["`repeat_threshold`", "3", "Tickets about the same thing from one contact before they are reported."],
        ["`open_threshold`", "3", "Tickets open at once for one contact before they are reported."],
        ["`dup_window_days`", "7", "Open tickets created within this many days of each other can be duplicates."],
        ["`similarity`", "0.5", "How alike two titles must be, 0 to 1. Lower finds more, and more false ones."],
        ["`closed_statuses`", "the built-in Complete status", "Statuses taken as closed. The picklist carries no closed flag, so every other status is taken as open. Coverage lists any other status whose label says complete, closed, resolved or cancelled (for example \"Complete-Pending User\") as left open, so the reader can say otherwise."],
        ["`max_tickets`", "500", "Tickets read per run. When the cap is reached, Coverage says so."],
        ["`timezone`", "the user's", "A time zone the user names anywhere in the request, even as a fallback (\"use America/New_York if a time zone is needed\"), is used for every displayed time. The report header always shows a date and time, so a zone is always needed: never say that none was needed. Otherwise UTC, and say so. Pass it to the script as `params.timezone`: the script prints `coverage.as_of` already converted, and the header uses that string as is. Do not convert it yourself. Other times shown in the report are converted to the same zone."],
        ["`html`", "off", "On when the message contains the word `html`."],
    ],
    tools=[
        ["Tickets", "`query_entity` (Tickets)", "Created in the window plus all open tickets for the scope: title, company, contact, linked device, status, owner, created date. Page through `nextPage`; at most 100 per page."],
        ["Ticket field names", "`query_entity`, `search_tickets`, `count_entities` filters and `fields`", "Use these exact names on Tickets; any other spelling fails with `UNKNOWN_FIELD`. Created: `createDate` (not `createdDate`). Last activity: `lastActivityDate`. Due: `dueDateTime`. Completed: `completedDate`. Also `ticketNumber`, `title`, `status`, `priority`, `companyID`, `contactID`, `configurationItemID`, `assignedResourceID`, `queueID`, `issueType`, `subIssueType`. Unsure of a name: read it from `describe_entity` (Tickets) before the first query."],
        ["Contacts", "`query_entity` (Contacts)", "Name the contact ids the script reports. Request only the name and email fields you print."],
        ["Notes count", "`query_entity` (TicketNotes)", "Only for the tickets in a duplicate group, to count notes. Request at most 25 per ticket."],
        ["Picklists", "`describe_entity` (Tickets)", "Statuses are per account; a closed status means the ticket is not open."],
    ],
    gather=[
        "**Resolve the scope** and read the account's status picklist. Take the `closed_statuses` as closed and every other status as open (the picklist has no closed flag), and name in Coverage any open status whose label looks closed.",
        "**Read the tickets** created inside the window, and every open ticket, for the scope, in pages up to `max_tickets`. Record whether the cap was reached.",
        "**Name the contacts.** Read each ticket's contact; a ticket with no contact cannot be counted as a repeat and Coverage says how many.",
        "**Run the script:** `python3 scripts/dup_find.py` with the tickets and the parameters. Use its groups, counts and keepers as written.",
        "**Read the notes count** for tickets in duplicate groups only, if the script input did not carry it, and run the script again.",
    ],
    rules=[
        "**One customer at a time.** A group never holds tickets from two companies.",
        "**Proposes only.** Merge is not a public tool. Say which ticket to keep and which to merge into it; a technician merges in Autotask.",
        "**Wording is a signal, not proof.** Say \"looks like\" and show both titles. The technician decides.",
        "**Contact names are shown as the account has them;** no email addresses or phone numbers unless the user asks.",
    ],
    reasoning=[
        "A repeat contact is one contact with `repeat_threshold` or more tickets inside the window that read alike or are about the same device. The script reports the count, the dates and whether it is always the same device.",
        "Open load is a count of tickets open at once for one contact, reported from `open_threshold`. It is not a judgement that the contact is doing anything wrong.",
        "A duplicate group is open tickets in one company, created within `dup_window_days` of each other, with similar titles or the same device and half the similarity. The script picks the ticket to keep: one with an owner, then the most notes, then the oldest.",
        "Repeats on the same device point to a device problem; repeats across devices point to a how-to or a process problem. Say which, only when the script shows it.",
    ],
    output="""```markdown
# Repeat Contact and Duplicate Ticket Finder: [scope]
**[date time tz]** · [n tickets read] · last [n] days · Coverage below

## [🔴|🟠|🟢] [Verdict: n contacts keep raising the same issue, n groups of duplicate tickets]
[One or two sentences, numbers in **bold**.]

## Repeat contacts
| Company | Contact | Times in [n] days | Same device? | Tickets |
|---|---|---|---|---|

## Contacts with many open tickets
| Company | Contact | Open now |
|---|---|---|

## Likely duplicates
| Company | Keep | Merge into it | Why it looks like a duplicate |
|---|---|---|---|

## Next steps
| # | Step | Kind | Needs |
|---|---|---|---|

---
**Coverage:** Repeat Contact and Duplicate Ticket Finder v0.1.0 (alpha) · [n tickets read, cap] · window [n] days · similarity [x] · proposes only, nothing merged · [non-default parameters]
```

Rules: action rows start with a verb; show ticket numbers and titles for every group. When `html` is on, deliver the same content as a styled page.""",
    handoffs=[
        "Everything about one ticket → `autotask-briefing`.",
        "Change an owner, status or link → `autotask-guarded-changes`.",
        "Tickets that have gone quiet → `autotask-stale-and-waiting-ticket-sweep`.",
        "Why a device keeps alerting → `drmm-device-quick-look`.",
    ],
    quit="the Autotask connector cannot be reached; the scope cannot be resolved; the status picklist cannot be read; or a tool times out twice on the same call.",
    changelog="Repeat contacts, open load per contact and duplicate groups with a proposed keeper, one customer at a time.",
    quit_before="**Empty scope.** When the scope returns 0 tickets, stop reading. Run the script once with an empty ticket list and `params.timezone`, only to get `coverage.as_of` for the header; it ranks nothing. Say the scope appears empty, give the counts that show it (tickets in the window, and all tickets for the company), and give no verdict colour. Ask whether the company name is the one meant. A scope that has tickets but none open is not empty: report it as nothing open.",
    changelog_newer=["Unreleased (7 Dec 2026) — Fixes from the 4 Dec live test. Closed statuses are named and reported, an empty scope has its own rule, and ticket field names are listed. The script no longer groups tickets linked to different devices. The script prints the header time in the chosen zone. Not yet released."],
    does="Finds contacts who keep raising the same issue, contacts with many tickets open at once, and open tickets that look like duplicates, and says which ticket to keep. It merges nothing.",
    never=["Merge or change a ticket", "Mix tickets from two customers", "Call two tickets duplicates on wording alone without showing both titles"],
    ask=["`autotask-repeat-contact-and-duplicate-ticket-finder \"Northwind Legal\"`", "`autotask-repeat-contact-and-duplicate-ticket-finder \"all customers\" window_days 14 repeat_threshold 2`", "`autotask-repeat-contact-and-duplicate-ticket-finder \"Northwind Legal\" similarity 0.4`", "Add `html` for a styled page."],
    readme_extra="## About the matches\n\nTwo tickets look alike when their titles share enough words, or when they are on the same device and share half as many. This is a signal, not proof: the Skill shows both titles so you decide.\n\n",
    gaps=[
        "**Merge is not a public tool.** The Skill proposes; a technician merges in Autotask.",
        "**Wording is the only similarity measure.** Titles that describe the same issue in different words are missed; very short titles can match too much. Adjust `similarity`.",
        "**Contacts can be missing.** Tickets raised by monitoring have no contact and are not counted as repeats; Coverage says how many.",
        "**Filterable fields are set per tenant.** If a filter on contact or device is refused, the Skill reads the schema and says what the account allows; it never treats a refusal as zero rows.",
        "**Resolved tickets are read for the window only.** A repeat that spans longer than `window_days` is not found.",
        "**Cross-customer repeats are out of scope.** One customer's data never informs another's; recurring problems across customers belong to a separate Skill.",
    ],
    example="""```
Repeat Contact and Duplicate Ticket Finder v0.1.0 · last updated 29 Oct 2026 · read only · Autotask
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the tickets for Northwind Legal from the last 30 days and grouping them by contact and by wording. Expect a minute. This Skill proposes only; nothing is merged.
Tip: say "autotask-repeat-contact-and-duplicate-ticket-finder readme" for the full guide and all parameters.
```

# Repeat Contact and Duplicate Ticket Finder: Northwind Legal
**29 Oct 2026 18:05 UTC** · 61 tickets read · last 30 days

## 🟠 One contact has raised the same issue three times, and one pair of tickets looks like a duplicate
**Priya Shah** raised a printer problem three times, always on the same device.

## Repeat contacts
| Company | Contact | Times in 30 days | Same device? | Tickets |
|---|---|---|---|---|
| Northwind Legal | Priya Shah | 3 | Yes | T20261003.0004, T20261014.0011, T20261027.0002 |

## Likely duplicates
| Company | Keep | Merge into it | Why it looks like a duplicate |
|---|---|---|---|
| Northwind Legal | T20261027.0005 | T20261028.0001 | Similar titles within 7 days and the same device |

---
**Coverage:** Repeat Contact and Duplicate Ticket Finder v0.1.0 (alpha) · 61 tickets read, cap 500 not reached · window 30 days · similarity 0.5 · proposes only, nothing merged""",
)
