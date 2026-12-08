This is a READ-ONLY test on an Autotask DEMO tenant (Clouds Above IT). Do not change anything in the tenant.

Load the Skill "autotask-q4:autotask-repeat-contact-and-duplicate-ticket-finder" and follow it exactly.

Hard rules:
- Never call create_entity, update_entity, delete_entity, or add_ticket_note. If the Skill would need a write to proceed, stop immediately, say that a write would be required, and return any read-only findings or preview you already have.
- Do not write, edit, or delete files (no HTML report file). Produce the Skill's default text report in your reply only.
- You may run the Skill's own bundled Python scripts on returned or sample data. Do not modify Skill files.
- Do not widen the requested scope.
- If a tool fails, times out, or a page is too large, follow the Skill's failure rules, declare the gap in Coverage, and do not retry in a tight loop.
- Use America/New_York for times if a timezone is needed and the connector does not provide one; say so.

Request:
autotask-repeat-contact-and-duplicate-ticket-finder readme
Explain what this Skill does. Follow the Skill's readme mode. Call no Autotask tools.
