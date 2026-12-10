# Account Change and Activity Audit — example output

Invented values. Hostnames and sites are made up. Shows the shape, not live data.

```
Account Change and Activity Audit v0.1.0 · last updated 9 Dec 2026 · read only · Datto RMM
Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.
Starting: reading the activity log for the account, 8 Dec 00:00 to 9 Dec 15:00 UTC. Expect a minute. This Skill only reads.
Tip: say "drmm-account-change-and-activity-audit readme" for the full guide and all parameters.
```

# Account Change and Activity Audit: the account
**9 Dec 2026 15:30 UTC** · window read: 8 Dec 00:00 to 8 Dec 15:35 (15.6 of 39 hours) · 50 rows · 6 users

## 🟠 1 action to review by 1 user
**tech1@example.com** generated API keys at component level **SUPER** on 8 Dec at 03:13 UTC. 15.6 of 39 hours were read; ask for more pages to read the rest.

## Actions to review
| When (UTC) | User | Action | Target | Detail | Device |
|---|---|---|---|---|---|
| 8 Dec 03:13 | tech1@example.com | user.generate.api.keys | tech1@example.com | component level SUPER, security level 28192 | — |

## Users
| User | Rows | Actions | Sources | Source IPs | First | Last |
|---|---|---|---|---|---|---|
| tech1@example.com | 2 | login 1, generate.api.keys 1 | web 1 | 1 | 8 Dec 03:12 | 8 Dec 03:13 |
| tech2@example.com | 2 | login 1, logout 1 | web 2 | 2 | 8 Dec 14:00 | 8 Dec 15:23 |

---
**Coverage:** Account Change and Activity Audit v0.1.0 (alpha) · window 8 Dec 00:00–9 Dec 15:00 UTC requested, 15.6 of 39 hours read · 1 page, stopped at page cap · 50 rows (8 user, 42 device) · 50 summaries cut · review terms default
