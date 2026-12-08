# Device Troubleshooter — known gaps

- **No live process view.** No ComStore component lists the top processes right now; the CPU and
  memory alerts' process lists are the evidence. A busy CPU monitor fills a page of 50 resolved
  alerts in minutes, so the alert history can cover less than an hour.
- **The activity log may be unavailable** (it returns errors on some tenants); then "was a job
  running when it was slow?" cannot be answered from RMM.
- **Components differ per account.** Accounts carry their own and older versions with different
  variables; the skill uses the account's definitions, and a step the account lacks is only a
  suggestion. `list_components` has no search, so a large catalogue costs several pages.
- **Running, polling and approval moved to Run Quick Job** (`drmm-run-quick-job`): job output,
  lengthy jobs, "ran, no result", cut-off output and the chat-based yes are its gaps now (see its
  `known-gaps.md`). This skill reads the result block it sends back.
- **The hand-over needs a host that can open another Skill.** Where it cannot, the skill shows the
  run request block and the user pastes it into Run Quick Job.
- **No ComStore Component restarts a named service.** Of the 271 scripts in the local ComStore copy,
  none does (18 Nov 2026, matched by name); the stopped-service playbook uses the account's own
  Component if it has one, else a plain-words suggestion. "Monitor Stopped Automatic Services" is a
  monitor and is never run.
- **An offline device cannot be repaired from RMM.** The not-checking-in playbook reads and
  suggests; it never proposes removing, resetting or killing the agent.
- **Windows first.** The playbooks and catalogue are Windows; Macs get reading and suggestions,
  plus any Mac components the account has.
- **Hosts may block calls** (approval prompts, auto mode); the skill waits and never works
  around them.
- **No ticket notes or alert resolution** — hand those to the technician or a ticketing skill.

## Measuring whether this worked

- The most likely cause names its evidence, and the user agrees it is plausible.
- Every run it requested ran only after a yes to Run Quick Job's preview; no ad hoc or invented code ever ran.
- This skill made no `create_job` call.
- After a fix, the verification step shows the symptom gone or explains why not.
- **The print queue cannot be read from Datto RMM.** The audit lists printers and drivers, not queued jobs. A spooler reset is verified by the spooler alert clearing and by the user printing a test page; the Skill says "cannot verify from RMM" and never calls it cleared on its own. Print Spooler Reset is a playbook here, not a separate Skill (Q4-DR-6 folded in, 18 Nov 2026).
