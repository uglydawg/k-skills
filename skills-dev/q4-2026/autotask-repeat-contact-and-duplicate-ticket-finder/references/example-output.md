# Repeat Contact and Duplicate Ticket Finder — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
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
**Coverage:** Repeat Contact and Duplicate Ticket Finder v0.1.0 (alpha) · 61 tickets read, cap 500 not reached · window 30 days · similarity 0.5 · proposes only, nothing merged
