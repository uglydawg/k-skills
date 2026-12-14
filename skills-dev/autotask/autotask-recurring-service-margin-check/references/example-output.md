# Recurring Service Margin Check — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Recurring Service Margin Check v0.2.0 · last updated 14 Dec 2026 · read only · Autotask
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the services on every active contract and what they cost this period. Expect a minute. Read only: no price is changed.
Tip: say "autotask-recurring-service-margin-check readme" for the full guide and all parameters.
```

# Recurring Service Margin Check: all active contracts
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
**Coverage:** Recurring Service Margin Check v0.2.0 (alpha) · billing periods that cover 13 Dec 2026 · 101 lines with a cost, 14 without (2 of them without a price too), 5 with no current period · margin floor 20 % · amounts in the currency Autotask returned, not converted · labour, charges and bundles not included
