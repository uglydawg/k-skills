# Alert-to-PSA Delivery Health — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Alert-to-PSA Delivery Health v0.1.0 · last updated 10 Dec 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading open alerts for the account. Expect a minute. This Skill only reads.
Tip: say "drmm-alert-to-psa-delivery-health readme" for the full guide and all parameters.
```

# Alert-to-PSA Delivery Health: the account
**10 Dec 2026 15:30 UTC** · 220 alerts (220 open) · Coverage below

## 🟠 22 open Critical/High alerts with no ticket; 20 ticket creation errors; webhook errors on 188 of 220 alerts.
**149** alerts have a ticket. **20** failed to make one, all at two sites. **188** alerts show only failed webhooks, which points at one webhook target.

## Ticket delivery
| Ticketed | Ticket creation error | Pending | No ticket rule |
|---|---|---|---|
| 149 | 20 | 0 | 51 |

## Open alerts with no ticket
| Priority | Raised (UTC) | Device | Site | Monitor | Ticket state | Webhook |
|---|---|---|---|---|---|---|
| Critical | 3 Sep 22:35 | ERP1 | Lab West | online_offline_status_ctx | no ticket rule | none |
| Critical | 4 Sep 08:10 | FILESRV1 | Lab West | comp_script_ctx | ticket creation error | all failed |

## Sites
| Site | Alerts | Ticketed | Ticket errors | Pending | No rule | Webhook failed |
|---|---|---|---|---|---|---|
| Lab East | 46 | 24 | 10 | 0 | 12 | 42 |
| Lab West | 23 | 8 | 10 | 0 | 5 | 19 |

---
**Coverage:** Alert-to-PSA Delivery Health v0.1.0 (alpha) · the account · 5 pages, complete · 220 alerts, 0 duplicates skipped
