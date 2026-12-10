# Stale and Waiting Ticket Sweep — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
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
**Coverage:** Stale and Waiting Ticket Sweep v0.1.0 (alpha) · 24 open tickets read, cap 300 not reached · quiet after 3 days (2 when waiting) · statuses taken as waiting: Waiting Customer, Waiting Vendor · drafts only, nothing posted
