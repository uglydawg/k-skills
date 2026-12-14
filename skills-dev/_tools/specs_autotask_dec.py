"""Three Autotask additions of 13 Dec 2026, outside Epic RMM-31255. Run: python3 skillgen.py specs_autotask_dec"""
from q1common import AT_PAGING

MAX_ROWS = ["`max_rows`", "3,000", "Rows read per entity. When the cap is reached, Coverage says so and the result is partial."]
TOP = ["`top`", "25", "Rows shown per table. The script says how many were cut."]
HTML = ["`html`", "off", "On when the message contains the word `html`."]
PEOPLE = ["People", "`query_entity` (Resources)", "Fields `id`, `firstName`, `lastName`, `isActive`, `licenseType`%s. Ask for no other field: email, phone, pay and cost fields are private and are never read or shown."]


def live(what):
    return "**Run from start to finish once, on a demo tenant.** On 14 Dec 2026 an assistant followed v0.1.0 read only and its figures were checked against the raw rows: %s. The changes in v0.2.0 come from that run." % what


def spec(name, title, script, banner, **k):
    """banner: the Starting line of the example; the example gets the start-up note in front"""
    start = "```\n%s v0.2.0 · last updated 14 Dec 2026 · read only · Autotask\nDeveloper note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.\nStarting: %s\nTip: say \"%s readme\" for the full guide and all parameters.\n```\n\n" % (title, banner, name)
    return dict(dict(name=name, title=title, script=script, quarter="q4-2026", version="0.2.0", date="2026-12-14", date_human="14 Dec 2026",
                     first_release=("0.1.0", "13 Dec 2026"), first_checked=True,
                     acts=False, execution="read only", type="Autotask Skill", product="Autotask",
                     compat="Requires the Autotask connector (the public Autotask tool set: query_entity, describe_entity). Python 3 for scripts/%s." % script),
                **dict(k, example=start + k["example"]))


SPECS = [
    spec("autotask-timesheet-gap-check", "Timesheet Gap Check", "timesheet_gaps.py",
         "reading time entries for 30 Nov to 4 Dec 2026, and 28 days before. Expect a minute. Read only: nothing is sent to anyone.",
         question="Who still has time to enter, and for which days?",
         desc=("Finds missing, short and late timesheet days in Autotask before time is approved or billed: working days with no entry, days under a set number of hours, entries made days after the work, and entries with no summary. "
               "Opens with a start-up note (version, expected wait). A bundled script does every count; people who never log time are counted apart, not listed as late. Read only: it sends no reminder and changes no entry. "
               "Use this whenever the user asks who has not filled in their timesheet, which days are missing, whether time is complete for last week or month, or which entries have no notes. For entries that bill wrongly, use autotask-billing-checks. For open work per person, use autotask-technician-workload-balance."),
         starting="reading time entries for [start] to [end], and 28 days before. Expect [a minute | a few minutes]. Read only: nothing is sent to anyone.",
         params=[
             ["`start`, `end`", "last full Monday to Friday", "First and last day checked, as dates. Today and later days are never checked, because they are not over: when the window reaches today, write yesterday as the end date in the start-up note."],
             ["`people`", "everyone who logs time", "Names, to check only those people. Give their ids to the script as `people_ids`: a named person is checked even when they have no entry at all."],
             ["`workdays`", "Monday to Friday", "Given to the script as numbers, Monday is 0: `[0,1,2,3,4]`."],
             ["`holidays`", "none", "Dates to skip. The connector cannot read the holiday calendar, so ask once when the window may contain a public holiday."],
             ["`min_hours`", "6", "A day with fewer hours than this is short. A day with leave on it is never short."],
             ["`late_days`", "2", "An entry made more than this many calendar days after the work is late."],
             ["`timezone`", "the user's, else UTC", "Used for the day an entry was made and for the header. The date worked has no time zone and is not shifted."],
             TOP, MAX_ROWS, HTML],
         tools=[
             PEOPLE[:2] + [PEOPLE[2] % ", `hireDate`" + " Filter `isActive` eq true."],
             ["Time", "`query_entity` (TimeEntries)", "Filter `dateWorked` gte 28 days before `start` and lte `end`. Fields `id`, `resourceID`, `dateWorked`, `createDateTime`, `hoursWorked`, `summaryNotes`, `timeEntryType`."],
             AT_PAGING],
         gather=[
             "**Set the window.** Turn \"last week\" or \"November\" into two dates and show them.",
             "**Read the people.** When the user named people, keep only those rows and put their ids in `params.people_ids`.",
             "**Read the time entries** from 28 days before `start`, so the script can tell who logs time. Read every page.",
             "**Run the script:** `python3 scripts/timesheet_gaps.py` with `{\"params\": {...}, \"resources\": [...], \"time_entries\": [...]}` on standard input, rows as returned. Use its numbers as written."],
         rules=[
             "**A gap is a question, not a finding about a person.** Leave, sickness, part-time hours and holidays can explain it. Say this once in the report.",
             "**Not a performance measure.** No ranking by hours worked, no comment on a person's effort.",
             "**Summary text stays in the data.** Say how many entries have no summary; do not quote the others."],
         reasoning=[
             "A person counts as someone who logs time when any entry exists in the window or the 28 days before it. Active people without one are only counted, unless the user named them: they may be sales, finance or disabled users. When they outnumber the people checked, say so under the verdict.",
             "Inactive people and API User licences are left out. Days before the hire date are not counted.",
             "Leave recorded as a time entry (vacation, sick, paid time off, personal) fills the day. Leave kept only as a time-off request cannot be read and looks like a missing day.",
             "Verdict: 🔴 when someone has a missing day, 🟠 when there are only short, late or blank entries, 🟢 when none. `nobody_logs` and `no_days` get no colour: say what was read and ask for another window.",
             "`days_most_missed` holds the days that more than half of the people checked missed, from four people up. Say such a day may be a holiday and offer to run again with that date skipped."],
         output="""```markdown
# Timesheet Gap Check: [start] to [end]
**[date time tz]** · [n people checked of n active] · Coverage below

## [🔴|🟠|🟢] [Verdict: n people have missing days]
[One or two sentences, numbers in **bold**. A gap can be leave or a holiday that Autotask does not show here.]

## People with gaps
| Person | Missing days | Short days | Late entries | No summary |
|---|---|---|---|---|

## Days most people missed
| Day | People |
|---|---|

## Next steps
| # | Step | Needs |
|---|---|---|

---
**Coverage:** Timesheet Gap Check v0.2.0 (alpha) · [start] to [end], [n] working days · [n] entries read, 28 days before the window included · [n] active people without any entry since [date], not listed · [n] API or inactive accounts left out · time-off requests and the holiday calendar cannot be read · [non-default parameters]
```

Write missing days as dates, short days as date and hours. Leave out an empty section.""",
         handoffs=["Entries that bill wrongly or wait for approval → `autotask-billing-checks`.", "Open work per person → `autotask-technician-workload-balance`.", "Completed tickets without time → `autotask-resolution-note-writer`."],
         quit="the Autotask connector cannot be reached; TimeEntries or Resources cannot be read with this login; the window lies in the future; or a tool times out twice on the same call.",
         changelog="Missing, short, late and blank time entries per person, from a bundled script.", live_note=live("1 to 13 December 2026, 232 active accounts. Only 2 people there log time, so a team-wide result has run on made-up rows only"),
         changelog_newer=["0.2.0 (14 Dec 2026) — A named person is checked even without any entry. Days most people missed are shown only from four people up, when more than half missed them. The report says how many active people were not checked."],
         does="Lists the working days with no or little time per person, entries made late and entries without a summary. It sends nothing and changes nothing.",
         never=["Send a reminder", "Add or change a time entry", "Rank people by hours"],
         ask=["`autotask-timesheet-gap-check` for last week", "`autotask-timesheet-gap-check \"November 2026\" holidays 2026-11-26`", "`autotask-timesheet-gap-check \"last week\" min_hours 7.5`", "Add `html` for a styled page."],
         gaps=[
             "**Time-off requests cannot be read.** The connector does not offer them. Leave shows only when it is a time entry.",
             "**The holiday calendar is not read.** Holidays are missing days until they are named in `holidays`.",
             "**Part-time patterns are not known.** Someone who works three days a week shows two missing days. Use `workdays` with `people` to check them apart.",
             "**Who logs time is a guess.** Someone who stopped logging more than 28 days ago is only in the count of people without any entry.",
             "**Timesheet submission is not checked.** The Skill sees entries, not whether the timesheet was submitted."],
         example="""# Timesheet Gap Check: 30 Nov to 4 Dec 2026
**13 Dec 2026 09:00 UTC** · 8 people checked of 14 active

## 🔴 Two people have missing days
**3** working days have no time. A gap can be leave or a holiday that Autotask does not show here.

## People with gaps
| Person | Missing days | Short days | Late entries | No summary |
|---|---|---|---|---|
| Dana Example | 1 Dec, 2 Dec | none | 0 | 0 |
| Lee Example | 4 Dec | 3 Dec (2.5 h) | 1 (5 days late) | 2 |

## Next steps
| # | Step | Needs |
|---|---|---|
| 1 | Ask Dana and Lee about the three days | Their manager |

---
**Coverage:** Timesheet Gap Check v0.2.0 (alpha) · 30 Nov to 4 Dec 2026, 5 working days · 212 entries read, 28 days before the window included · 6 active people without any entry since 2 Nov, not listed · 3 API or inactive accounts left out · time-off requests and the holiday calendar cannot be read"""),

    spec("autotask-recurring-service-margin-check", "Recurring Service Margin Check", "service_margin.py",
         "reading the services on every active contract and what they cost this period. Expect a minute. Read only: no price is changed.",
         question="Which recurring services are sold at or below cost?",
         desc=("Compares price and cost for every recurring service on active Autotask contracts in the current billing period, and lists the lines sold below cost, at cost or under a margin floor, with the monthly amount and the companies they sit with. "
               "Opens with a start-up note (version, expected wait). A bundled script does every calculation and puts quarterly lines on a monthly basis; a line with no cost recorded is reported as not known, never as full margin. Read only: it changes no price. "
               "Use this whenever the user asks which services lose money, what margin a customer's contract makes, whether a vendor price rise was passed on, or which services have no cost. For project margin, use autotask-project-margin-check. For contract end dates and hours used, use autotask-contract-usage-and-renewal-watch."),
         starting="reading the services on [scope] and what they cost this period. Expect [a minute | a few minutes]. Read only: no price is changed.",
         params=[
             ["`scope`", "all active contracts", "A company, or one contract. Name it in the header."],
             ["`margin_floor`", "20", "Margin in percent under which a line is listed as thin."],
             TOP, MAX_ROWS, HTML],
         tools=[
             ["Company", "`query_entity` (Companies)", "Only for a company scope: filter `companyName` contains the name. Ask when several match."],
             ["Contracts", "`query_entity` (Contracts)", "Filter `status` eq 1 (Active), plus `companyID` for a company scope. Fields `id`, `contractName`, `companyID`, `status`."],
             ["Service lines", "`query_entity` (ContractServices)", "Filter `contractID` in the contract ids, 50 at a time. Fields `id`, `contractID`, `serviceID`, `invoiceDescription`, `internalDescription`."],
             ["Price, cost and units", "`query_entity` (ContractServiceUnits)", "Filter `startDate` lte today and `endDate` gte today. Fields `id`, `contractServiceID`, `units`, `price`, `cost`, `startDate`, `endDate`. Price and cost are totals for the period, not per unit."],
             ["Service names", "`query_entity` (Services)", "Filter `id` in the service ids, 50 at a time. Fields `id`, `name`."],
             AT_PAGING],
         gather=[
             "**Resolve the scope** and read the active contracts.",
             "**Read the service lines** of those contracts, every page.",
             "**Read the current period** of each line, and the service names.",
             "**Run the script:** `python3 scripts/service_margin.py` with `{\"params\": {...}, \"contracts\": [...], \"contract_services\": [...], \"units\": [...], \"services\": [...]}` on standard input, rows as returned. Use its numbers as written."],
         rules=[
             "**No cost recorded is not a margin.** Autotask holds 0 when nobody filled in the cost. List those lines apart and never add them to a margin.",
             "**No price advice.** Show the gap. Whether to raise a price, change a vendor or keep a loss-leader is the user's decision.",
             "**Margins are internal.** Say once that the report is not for customers."],
         reasoning=[
             "Margin is price minus cost for the current billing period, divided by the months in that period.",
             "Kinds, worst first: below cost, at cost, under the floor. Below-cost lines are ordered by the monthly loss.",
             "A line with no units period that covers today is counted apart: it is not billing now.",
             "Verdict: 🔴 when a line is below cost, 🟠 when lines are at cost or under the floor, or when some or all lines have no cost recorded, 🟢 when every line has a cost and clears the floor.",
             "The same service under cost at several companies points to one vendor price. Say so when the rows show it."],
         output="""```markdown
# Recurring Service Margin Check: [scope]
**[date time tz]** · [n active contracts, n service lines] · Internal, not for customers · Coverage below

## [🔴|🟠|🟢] [Verdict: n services are sold below cost]
[One or two sentences: the monthly loss, and how many lines have no cost. Numbers in **bold**. When no line is flagged but costs are missing: "No service with a known cost is below the floor; n lines have no cost recorded".]

## Lines to look at
| Company | Contract | Service | Units | Price a month | Cost a month | Margin | Why |
|---|---|---|---|---|---|---|---|

## Margin by company
| Company | Lines flagged | Margin, lines with a cost |
|---|---|---|

## No cost recorded
| Company | Contract | Service | Units | Price a month |
|---|---|---|---|---|

## Next steps
| # | Step | Needs |
|---|---|---|

---
**Coverage:** Recurring Service Margin Check v0.2.0 (alpha) · billing periods that cover [date] · [n] lines with a cost, [n] without ([n] of them without a price too), [n] with no current period · margin floor [n] % · amounts in the currency Autotask returned, not converted · labour, charges and bundles not included · [non-default parameters]
```

Leave out an empty section. Show a cut list as "n more". Margin by company: the companies with a flagged line, or every company returned when the user asked what a customer makes or named one. Rows in No cost recorded that look the same are separate lines in Autotask: give the number of lines per company, contract and service once instead of repeating the row.""",
         handoffs=["Contract ending or over its hours → `autotask-contract-usage-and-renewal-watch`.", "Project margin → `autotask-project-margin-check`.", "Change a price → the contract in Autotask; no Skill writes prices."],
         quit="the Autotask connector cannot be reached; the scope cannot be resolved; contracts or service lines cannot be read with this login; or a tool times out twice on the same call.",
         changelog="Margin per recurring service line for the current period, with lines that have no cost kept apart.", live_note=live("63 active contracts, 208 service lines, 125 of them with a cost. No line there was below cost, so that path has run on made-up rows only"),
         changelog_newer=["0.2.0 (14 Dec 2026) — Margin per company also for companies with no flagged line. Lines without a cost show their contract, and those without a price too are counted apart. Wording added for a result where no line is flagged but costs are missing."],
         does="Lists recurring services sold below cost, at cost or under your margin floor, with the monthly amount, and the lines where Autotask holds no cost. It changes no price.",
         never=["Change a price or a cost", "Count a line without a cost as profit", "Tell you what to charge"],
         ask=["`autotask-recurring-service-margin-check`", "`autotask-recurring-service-margin-check \"Northwind Legal\"`", "`autotask-recurring-service-margin-check margin_floor 30`", "Add `html` for a styled page."],
         gaps=[
             "**Service bundles are not read.** Only single services on a contract are checked.",
             "**Labour is not included.** A service with a good margin can still lose money on support time.",
             "**Currencies are not converted.** With contracts in several currencies, do not add the totals together.",
             "**A cost of 0 that is correct** (an in-house service) is listed as not recorded.",
             "**The cost is what Autotask holds.** When a vendor price rose and nobody changed it there, the margin looks better than it is."],
         example="""# Recurring Service Margin Check: all active contracts
**13 Dec 2026 09:00 UTC** · 41 active contracts, 120 service lines · Internal, not for customers

## 🔴 One service is sold below cost
It loses **30.00** a month. **14** lines have no cost recorded.

## Lines to look at
| Company | Contract | Service | Units | Price a month | Cost a month | Margin | Why |
|---|---|---|---|---|---|---|---|
| Northwind Legal | Managed Services | Mail Security | 30 | 60.00 | 90.00 | -50.0 % | below cost |
| Contoso Dental | Managed Services | Workstation Backup | 12 | 120.00 | 108.00 | 10.0 % | under the floor |

## Next steps
| # | Step | Needs |
|---|---|---|
| 1 | Check the Mail Security cost against the vendor invoice | Finance |
| 2 | Fill in the cost on the 14 lines without one | Contract owner |

---
**Coverage:** Recurring Service Margin Check v0.2.0 (alpha) · billing periods that cover 13 Dec 2026 · 101 lines with a cost, 14 without (2 of them without a price too), 5 with no current period · margin floor 20 % · amounts in the currency Autotask returned, not converted · labour, charges and bundles not included"""),

    spec("autotask-technician-workload-balance", "Technician Workload Balance", "workload.py",
         "reading open tickets and open project tasks per technician. Expect a minute. Read only: nothing is reassigned.",
         question="Who has too much open work, and what has no owner?",
         desc=("Shows open tickets and open project work per technician in Autotask: ticket count, overdue tickets, oldest ticket, and planned task hours due in the next two weeks. Marks who is well above the team's middle, and lists apart the work with no owner and work still assigned to inactive people. "
               "Opens with a start-up note (version, expected wait). A bundled script does every count. Read only: it reassigns nothing. "
               "Use this whenever the user asks who is overloaded, who could take more work, how tickets are spread over the team, or what is unassigned across tickets and projects. For today's urgent tickets and SLA risk, use morning-standup. For a proposed owner per new ticket, use autotask-ticket-triage-and-routing."),
         starting="reading open tickets and open project tasks for [scope]. Expect [a minute | a few minutes]. Read only: nothing is reassigned.",
         params=[
             ["`scope`", "all open work", "A queue narrows the tickets only; tasks have no queue. Named people narrow the table, not the middle they are compared with."],
             ["`heavy_factor`", "1.5", "A person is heavy from this many times the middle (median) ticket count."],
             ["`min_tickets`", "5", "Nobody is heavy on tickets below this count."],
             ["`horizon_days`", "14", "Task hours due from today over this many days are added up."],
             ["`hours_per_day`", "6", "Hours a person can plan per working day. More task hours due than that is heavy."],
             ["`workdays`", "Monday to Friday", "Given to the script as numbers, Monday is 0: `[0,1,2,3,4]`."],
             ["`timezone`", "the user's, else UTC", "Decides which day is today for task end dates, and is used in the header. Pass it to the script."],
             TOP, MAX_ROWS, HTML],
         tools=[
             PEOPLE[:2] + [PEOPLE[2] % "" + " Filter `id` gt 0, so inactive owners are found too."],
             ["Open tickets", "`query_entity` (Tickets)", "Filter `completedDate` notExist, plus `queueID` for a queue scope. Fields `id`, `assignedResourceID`, `queueID`, `createDate`, `dueDateTime`."],
             ["Open tasks", "`query_entity` (Tasks)", "Filter `completedDateTime` notExist and `status` ne 5 (Complete). Fields `id`, `assignedResourceID`, `endDateTime`, `remainingHours`."],
             AT_PAGING],
         gather=[
             "**Resolve the scope.** Read queue ids from `describe_entity` (Tickets) when a queue is named.",
             "**Read the people, the open tickets and the open tasks**, every page.",
             "**Run the script:** `python3 scripts/workload.py` with `{\"params\": {...}, \"resources\": [...], \"tickets\": [...], \"tasks\": [...]}` on standard input, rows as returned. Use its numbers as written."],
         rules=[
             "**Not a performance measure.** Open work shows where work sits, not how well someone works. Say so once.",
             "**Suggest, never reassign.** Say who carries little open work. The user decides who takes what; the change goes through `autotask-guarded-changes`.",
             "**Skills, leave and shifts are not in the data.** Say so before naming someone who could take work."],
         reasoning=[
             "Heavy on tickets: at or above `heavy_factor` times the middle count of people who have tickets, and at least `min_tickets`. With one ticket owner there is nobody to compare with.",
             "Heavy on task hours: remaining hours on tasks due within `horizon_days` above what fits in the working days. Overdue task hours are shown apart and do not make a person heavy, because old projects are often left open.",
             "Only the primary owner counts. Secondary resources on a ticket or task are not read.",
             "Verdict: 🔴 when someone is heavy, 🟠 when nobody is but a ticket or a task has no owner or an inactive one, 🟢 when neither. `no_work` gets no colour.",
             "When most tickets have no owner, lead with that and put No owner before the table per person: the spread between people then says little. When nobody owns a ticket, `median_tickets` is empty: say that overload on tickets cannot be judged."],
         output="""```markdown
# Technician Workload Balance: [scope]
**[date time tz]** · [n open tickets, n open tasks] · Coverage below

## [🔴|🟠|🟢] [Verdict: n people carry far more than the rest | Nobody stands out, but n tickets and n tasks have no owner | Work is spread evenly]
[One or two sentences, numbers in **bold**. Open work shows where work sits; it is not a performance measure.]

## Open work per person
| Person | Open tickets | Overdue | Oldest (days) | Open tasks | Task hours due in [n] days | Overdue task hours | Heavy on |
|---|---|---|---|---|---|---|---|

## No owner
| Queue | Open tickets |
|---|---|

## Assigned to someone inactive
| Person | Open tickets | Open tasks |
|---|---|---|

## Next steps
| # | Step | Needs |
|---|---|---|

---
**Coverage:** Technician Workload Balance v0.2.0 (alpha) · heavy from [n] tickets (middle [n]) or [n] task hours by [date] · [n] active people without open work · [n] tasks without remaining hours · leave, shifts, skills and secondary resources not included · [non-default parameters]
```

Leave out an empty section. Give the unassigned tasks in one line under No owner.""",
         handoffs=["Urgent tickets and SLA risk now → `morning-standup`.", "A proposed owner per ticket → `autotask-ticket-triage-and-routing`.", "Change an owner → `autotask-guarded-changes`.", "Missing time entries → `autotask-timesheet-gap-check`."],
         quit="the Autotask connector cannot be reached; the scope cannot be resolved; tickets or people cannot be read with this login; or a tool times out twice on the same call. When only tasks cannot be read, report tickets alone and say so.",
         changelog="Open tickets and planned task hours per person, with unowned work apart.", live_note=live("332 open tickets and 631 open tasks. No open ticket there had an owner, so the comparison between ticket owners has run on made-up rows only"),
         changelog_newer=["0.2.0 (14 Dec 2026) — Tasks without an owner now count for the verdict; before, they were ignored when every ticket had one. Today follows the user's time zone. Wording added for a team where work has no owner."],
         does="Shows how open tickets and planned project hours are spread over your technicians, who is well above the middle, and which work has no owner. It reassigns nothing.",
         never=["Reassign a ticket or a task", "Judge how well someone works", "Guess who is on leave or who has the skills"],
         ask=["`autotask-technician-workload-balance`", "`autotask-technician-workload-balance \"Service Desk queue\"`", "`autotask-technician-workload-balance horizon_days 7 hours_per_day 5`", "Add `html` for a styled page."],
         gaps=[
             "**Leave and shifts are not known.** The connector does not offer time-off requests or appointments.",
             "**Tickets are counted, not weighed.** Ten password resets count the same as ten outages.",
             "**Secondary resources are not counted.** Work shared with a second person shows only at the primary owner.",
             "**Task hours depend on project upkeep.** Remaining hours and end dates that nobody maintains give a wrong picture; overdue hours are shown apart for that reason.",
             "**Service calls are not included.** Their link to tickets cannot be read with the connector."],
         example="""# Technician Workload Balance: all open work
**13 Dec 2026 09:00 UTC** · 64 open tickets, 38 open tasks

## 🔴 One person carries far more than the rest
**Dana Example** has **21** open tickets; the middle is **8**. **9** tickets have no owner. Open work shows where work sits; it is not a performance measure.

## Open work per person
| Person | Open tickets | Overdue | Oldest (days) | Open tasks | Task hours due in 14 days | Overdue task hours | Heavy on |
|---|---|---|---|---|---|---|---|
| Dana Example | 21 | 6 | 34 | 3 | 12 | 0 | tickets |
| Lee Example | 8 | 1 | 12 | 9 | 31 | 4 | |
| Sam Example | 5 | 0 | 6 | 2 | 8 | 0 | |

## No owner
| Queue | Open tickets |
|---|---|
| Service Desk | 9 |

## Next steps
| # | Step | Needs |
|---|---|---|
| 1 | Give the 9 unowned tickets an owner | Dispatcher |
| 2 | Look at Dana's 6 overdue tickets for ones to hand over | Team lead |

---
**Coverage:** Technician Workload Balance v0.2.0 (alpha) · heavy from 12 tickets (middle 8) or 60 task hours by 26 Dec 2026 · 2 active people without open work · 0 tasks without remaining hours · leave, shifts, skills and secondary resources not included"""),
]
