# Run Quick Job — known gaps

Version 0.1.0

- **Not yet run against a live tenant.** The path comes from the Device Troubleshooter (v0.2.1), which ran live on a sandbox account on 3 and 4 Oct 2026. Run Quick Job itself has not. The first live run is the acceptance test.
- **Approval goes through the chat.** The yes (typed, or from the confirmation card) reaches the connector through Claude. Server-team ask: MCP elicitation on `create_job`, so the host asks the user directly and the approval never depends on the model. This Skill is the single place where approval is built, so the ask is made once. Open in the Epic: where each run is recorded, who is named as the actor, and what happens on a failed run.
- **No approval record of its own.** The activity log shows the job and the API user, not the person who approved or the Skill that asked. "Approved by" in "Jobs run" is the name the host knows, or "the user in chat".
- **Component Level and Security Level are not checked.** The public API has no endpoint that resolves what the signed-in user may run. The connector's own key limits apply. Open ask: a Security Level resolution endpoint and a filtered Component catalogue with variable metadata.
- **`list_components` has no search.** A large catalogue costs several pages (25 each); the Skill reads at most 16 and says when it stopped.
- **Job output can arrive cut off, or not at all.** Output arrives when the job finishes. Production gap: job stdout and stderr retrieval. The Skill says where output stops and never reports "no output" for a running job.
- **Old Components can succeed without a result.** The Skill reads stderr and says "ran, no result".
- **Restart jobs end with the device going offline.** The Skill reports "job sent, device restarting" and checks later. It does not call that a failure.
- **Some fields lag after a run** (a restart flag, patch status, audit values such as disk space). The Skill states when it read them and offers a second look; it never calls a lagging field failed.
- **Windows first.** The shared path and the Components are Windows. Macs and Linux get reading and plain-words suggestions, plus any Components of the matching OS the account has.
- **One device per run.** By design for now. A queue for several runs on the same device, each approved, is not built.
- **Hosts may block write calls** (approval prompts, auto mode). The Skill waits and never works around them.
- **Another Skill cannot always be called.** Where the host cannot hand over to Run Quick Job, the sending Skill shows the run request block and stops (see `run-request.md`).
- **Buttons need a widget-capable host.** Without inline widgets the Skill asks in text.

## Measuring whether this worked

- Every job ran only after a yes to its exact preview; no ad hoc or invented code ever ran.
- Every run ends with cleared, unchanged or cannot verify, with the field named.
- Ratio of approved to dismissed previews, and share of approved runs where the finding was gone afterwards (Epic metric "Fix success").
