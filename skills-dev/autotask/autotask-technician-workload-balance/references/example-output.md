# Technician Workload Balance — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Technician Workload Balance v0.2.0 · last updated 14 Dec 2026 · read only · Autotask
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading open tickets and open project tasks per technician. Expect a minute. Read only: nothing is reassigned.
Tip: say "autotask-technician-workload-balance readme" for the full guide and all parameters.
```

# Technician Workload Balance: all open work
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
**Coverage:** Technician Workload Balance v0.2.0 (alpha) · heavy from 12 tickets (middle 8) or 60 task hours by 26 Dec 2026 · 2 active people without open work · 0 tasks without remaining hours · leave, shifts, skills and secondary resources not included
