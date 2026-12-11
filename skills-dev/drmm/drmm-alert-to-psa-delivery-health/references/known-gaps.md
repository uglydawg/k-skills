# Alert-to-PSA Delivery Health — known gaps

Version 0.1.0

- **No error text.** `TICKET_CREATION_ERROR` and `WEBHOOK_EXECUTION_ERROR` come with no reason, target or time. The full Alert schema in the API has `responseActions`; the connector does not return it.
- **No PSA read.** A ticket number is not checked against Autotask; a deleted or merged ticket still counts as ticketed.
- **Resolved alerts are a sample.** Resolved pages come newest first (test tenant: 100 rows covered the last 24 hours), so a stopped read covers only the most recent resolved alerts.
- **Repeat actions.** `actions` can list the same action more than once (retries). Webhook counts use every entry.
- **No monitor configuration.** Which monitors have a ticket response is inferred from alerts, not read from the policy.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
