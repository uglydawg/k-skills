# Datto RMM Skills: new ideas, how generation works, review findings

2 Dec 2026. Branch `fix/q4-drmm-skill-test-fixes` (d75125d, bf7c2a4) against `main` (dedb266).

## 1. New Datto RMM Skills

Checked against the 14 Q4 Skills, the 18 + 18 Q1 2027 drafts, the 6 backlog drafts and the 9 released `drmm-*` Skills. None of these overlaps an existing name or purpose. Tools are drmm v0.4.0.

| # | Skill | What it does | Tools | Writes | Known limit |
|---|---|---|---|---|---|
| 1 | `drmm-computer-lifecycle-planning` | Lists devices by hardware age, RAM, disk type and CPU generation, and groups them into replace now, replace this year and keep. Device Troubleshooter already hands off to this name, and the Skill doesn't exist. | `list_devices`, `get_device_audit`, `get_device` | None | Warranty date: I haven't checked whether the connector returns it. Purchase date isn't in Datto. |
| 2 | `drmm-udf-hygiene-and-backfill` | Finds empty, inconsistent or free-text UDFs (for example, "Client contact" spelled 4 ways) per site and proposes values. Writes only after a preview and a yes. | `list_devices`, `get_device`, `update_device_udfs` | `update_device_udfs` (preview, then confirm) | It is the first Skill to use `update_device_udfs`, so it needs its own write gate and test. |
| 3 | `drmm-alert-action-delivery-health` | Counts alert actions by result (`WEBHOOK_EXECUTION_ERROR`, email, ticket) across open alerts and reports where PSA or webhook delivery is failing. In the 1 Dec test, nearly every alert showed a webhook error. | `list_alerts`, `get_alert` | None | Covers delivery status only. The connector has no webhook config read. |
| 4 | `drmm-orphaned-alert-cleanup` | Finds open alerts whose device is gone, has moved site or sits in a site that doesn't match `source.site_name` (the MIA21 case on RSIT). Offers to resolve them in a batch, one preview per alert. | `list_alerts`, `get_device`, `list_sites`, `resolve_alert` | `resolve_alert` (preview, then confirm) | The same write-gate issues as trifecta (finding 1 below) apply. Build the gate once and share it. |
| 5 | `drmm-software-version-drift` | For one app (or the top N apps) across a site, shows the version spread and lists devices more than one version behind. Software Finder answers "who has X". This answers "who is behind on X". | `list_devices`, `list_device_software` (paged) | None. Hands off to Run Quick Job to update. | One `list_device_software` page per device. Large sites need a page budget. |
| 6 | `drmm-component-catalogue-review` | Lists duplicate, renamed and unused Components. "Unused" means no job in the activity log for N days. Flags Components whose category blocks scripts-only rules (the "List Software Installation Actions" case). | `list_components`, `list_activity_logs` (time-bounded) | None | The activity log has no actor field. The 8-page Component limit (400) can hide some. |
| 7 | `drmm-device-decommission-pack` | Before Stale & Ghost's "Remove", collects one device's last audit, software, UDFs, last user, open alerts and recent jobs into a record to file in IT Glue or a ticket. | `get_device`, `get_device_audit`, `list_device_software`, `list_alerts`, `list_activity_logs` | None | The record is only as fresh as the last audit, which can be up to 24 hours old. |

Suggested order: 1 (fixes a dangling hand-off), 4 and 3 (both from real test findings), then 2 (needs the UDF write gate designed first).

## 2. How skill generation works

```
_tools/spec_<name>.py  --(python3 _tools/skillgen.py spec_<name>)-->  q4-2026/<name>/
  SPEC or SPECS = dict                                                 SKILL.md
                                                                       references/readme-guide.md
                                                                       references/known-gaps.md
                                                                       references/example-output.md
                                                                       references/quick-job-path.md   (acts, Datto path)
                                                                       references/run-request.md      (handoff_runs)
                                                                       references/rules.json + scripts/tally.py (rules_json)
```

- **Spec.** A Python dict with these keys:
  - text: `name`, `title`, `desc`, `question`, `does`, `starting`, `example`, `changelog`, `readme_extra`
  - tables: `tools` (rows of [use, tool, notes]), `params`, `gaps`
  - steps: `gather`, `reasoning`, `output`, `act`, `ask`, `quit`, `never`
  - flags: `acts`, `no_path`, `ticket_writes`, `handoff_runs`, `rules_json`
- **Shared rules.** `common_rules()` adds one rule block by flag, in this order:
  1. `handoff_runs` → HANDOFF
  2. `ticket_writes` → TICKET
  3. `no_path` → API
  4. `acts` → ACT
  5. otherwise → READ
- **Frontmatter.** `yq()` escapes every field as a YAML double-quoted string.
- **Fixed values.** `AUTHOR` is fixed in skillgen.py. The date defaults to `2026-10-29` unless the spec sets `date` and `date_human`. The Changelog section always says "first version".
- **Running it.** A run overwrites the four generated files without asking. Nothing records which Skills are generated.

**Generated (6):** itglue-documentation-coverage-league (spec_itg1), itglue-configuration-hygiene (spec_itg2), trifecta-close-out-sweep (spec_closeout), autotask-ticket-triage-and-routing (spec_triage), autotask-stale-and-waiting-ticket-sweep (spec_stale), autotask-repeat-contact-and-duplicate-ticket-finder (spec_dup).

**Hand-written (8):** all `drmm-*` Q4 Skills. Disk, patch and reboot share generated-looking sections but have no spec in `_tools/`.

**Regen check (2 Dec).** I regenerated all 6 in a scratch copy. Five came out byte-identical to the repo. trifecta-close-out-sweep did not: a regen puts back v0.1.0, `list_open_alerts`, `list_device_resolved_alerts` and 100-alert pages, and drops the 0.1.1 changelog line. The fixes in d75125d were made in SKILL.md only.

## 3. Review findings

Sources:
- my own pass
- testing, maintainability and simplification specialists
- a Claude adversarial pass
- a red-team pass
- Codex (gpt-6-sol)

Every path:line was re-read on disk. Most findings are older than this branch. The branch changed docs only (12 files).

**Pre-Landing Review: 29 issues (6 critical, 23 informational)**

Gate edits: none: no test or CI files in diff (`gstack-gate-diff`: listed=0, unmatched=13).

### Critical (block a live write run of these Skills)

| # | Where | Problem | Fix | Found by |
|---|---|---|---|---|
| C1 | `trifecta-close-out-sweep/SKILL.md:88` (also :64) | `resolve_alert` previews unless `confirm: true`. The Skill never mentions `confirm`. After approval, the alert stays open, the read-back can look fine and the ticket note says resolved. | Say: one `confirm: true` call per ticked `alert_uid`. A preview response counts as a failed write: stop. | adversarial, red team, Codex |
| C2 | `trifecta-close-out-sweep/SKILL.md:86`, `:87`, `:110` | Line 86 has every item "pre-ticked". Line 87 says "Nothing is preselected". The report asks for a bare "approve". The `batch_id` the yes binds to is made up by the model, since `close_out.py` emits none. | Items start unticked. `close_out.py` emits a `batch_id` (a hash of the alert_uids and actions). Any untick re-runs the script. | adversarial, red team, Codex |
| C3 | `trifecta-close-out-sweep/SKILL.md:88` (proof read at :72) | Proof is read once. Approval can come hours later, with no expiry and no re-read. A device that dropped offline again gets its alert resolved, and its ticket gets a note saying it is online. | Re-read the proof field before each write and skip the item if it no longer holds. Add a 10-minute expiry, as in quick-job-path. | red team, Codex |
| C4 | `trifecta-close-out-sweep/SKILL.md:73` | Tickets are matched by device, time and ticket text. Alerts already carry `ticketNumber` (connector-notes.md:45). Hostname collisions or customer-written ticket text can attach a note to the wrong ticket. | Use `ticketNumber`. Fall back to search only when it is empty, and then write no note until the user picks the ticket. | red team, Codex |
| C5 | `trifecta-close-out-sweep/scripts/close_out.py:41` | `ticket_open is not False` treats "not read" (null) as open, so notes can go on closed tickets. This contradicts SKILL.md:72 and :80. | `is True`. Report "ticket state not read". | adversarial, red team, Codex |
| C6 | `drmm-run-quick-job/references/confirm-card.md:59` (fields :32, :44) | `[hostname]`, `[site]` and `[logged-on user]` are pasted into HTML and into a `sendPrompt('Yes, run ... on [hostname] ...')` string with no escaping rule. A crafted device or user name can break out of the string in a host that runs the widget. | Require HTML escaping for display fields and `JSON.stringify` for every value inside `sendPrompt`. Or send only the `request_id`. | Codex |

### Informational

| # | Where | Problem | Fix |
|---|---|---|---|
| I1 | `_tools/spec_closeout.py:11` (and `skillgen.py:181`) | A regen of trifecta reverts d75125d: `list_open_alerts`, `list_device_resolved_alerts`, 100 per page, v0.1.0 and no 0.1.1 changelog. The other 5 specs regenerate byte-identical. | Port the fixes into the spec. Make the changelog a spec list. |
| I2 | `drmm-morning-pulse/SKILL.md:225`, `:77`, `:174`; `drmm-alert-noise-review/SKILL.md:67` | Paging says `next_page` and `search_after`. drmm v0.4.0 uses `nextCursor` → `cursor` (connector-notes.md:108). | Replace with `nextCursor`/`cursor`. |
| I3 | `drmm-morning-pulse/SKILL.md:121`; `drmm-alert-noise-review/SKILL.md:108`, `:132`, `:267` | Page budgets assume 100 alerts per page. At 50 per page, coverage halves (1,000 → 500 and 400 → 200). Noise Review can return CLEAN without reading every page. | Double the budgets, or mark the verdict partial when the cursor is not exhausted. |
| I4 | `drmm-stale-and-ghost-devices/SKILL.md:195` | "Signs of life" reads one page of 20 alerts. Offline alerts fill it, which pushes the device toward Remove. | Page, or filter out offline alerts first. |
| I5 | `drmm-stale-and-ghost-devices/SKILL.md:153`; `drmm-morning-pulse/SKILL.md:71` | The denominator comes from `count` with `max: 1`. The connector says `count` is the size of this page and `total` is the full match. | Re-check live. Use `total`. |
| I6 | `drmm-reboot-debt-finder/scripts/reboot_rank.py:50`, `:36` | `patch_status: RebootRequired` is ignored, and a null `logged_on_user` puts the device in "Can restart now". | Check both flags. Return "unknown: ask" when the user is null. |
| I7 | `drmm-disk-space-rescue-and-forecast/scripts/disk_rank.py:53`, `:63`; `SKILL.md:122` | If every audit fails, the result is 0 rows and a green verdict. Devices are counted by hostname. | No verdict when devices with audits = 0. Count by device_uid. |
| I8 | `itglue-documentation-coverage-league/scripts/doc_league.py:21` to `:31` | `read_complete=false` orgs still land in "none". Codex reproduced this. | Exclude partial reads from the ranking. |
| I9 | `itglue-configuration-hygiene/scripts/config_hygiene.py:29`, `:55` | The serial and MAC index is global, so one org's config can match another org's device. | Key by org and site. |
| I10 | `itglue-configuration-hygiene/scripts/config_hygiene.py:41` | Two forms of the same MAC on one config make it a duplicate of itself. | Use a set of distinct config ids per key. |
| I11 | `itglue-configuration-hygiene/SKILL.md:62`, `:70`; `_tools/spec_itg2.py:10` | `get_device_by_mac` is not a v0.4.0 tool. Serial and MAC come only from `get_device_audit`, which is not in the tool table. | Fix the spec, then regenerate. |
| I12 | `autotask-repeat-contact-and-duplicate-ticket-finder/scripts/dup_find.py:46`, `:107` | The transitive union groups tickets 12 days apart as "within 7 days". | Check the window from group min to max. |
| I13 | `autotask-ticket-triage-and-routing/scripts/triage_rank.py:40` | `majority()` returns a plurality: 2 of 10 passes. | Require more than half, or say "most common". |
| I14 | `triage_rank.py:94`; `autotask-ticket-triage-and-routing/SKILL.md:77` | Ticket resolution text goes into the "first step" the model states. That is an injection path. | Quote it as data and never as an instruction. |
| I15 | `autotask-stale-and-waiting-ticket-sweep/scripts/stale_rank.py:49`, `:44` | The status check runs before `last_note_by`, so a customer reply is ranked as waiting on the customer. No dates at all gives a TypeError. | Reorder. Guard None. |
| I16 | `drmm-patch-failure-recovery/scripts/patch_cause.py:52` | `HEX.fullmatch` drops `0X...` and "Error 0x..." codes. An int raises a TypeError. | `HEX.search(str(code))` with `re.I`. |
| I17 | `trifecta-close-out-sweep/scripts/close_out.py:53` | `batch_cap` 0 gives ZeroDivisionError. `{}` gives KeyError (also in doc_league). There are no tests for any of the 9 scripts. | One assert fixture per script. |
| I18 | `_shared/quick-job-path.md:21` (all 4 copies, `drmm-run-quick-job/SKILL.md:106`) | The confirm call uses a fresh `request_id`, so it loses the connector's dedupe. A retry or double yes runs the job twice. | Reuse the preview's id. Check with the connector team first. |
| I19 | `drmm-run-quick-job/references/run-request.md:5`, `:32` | Disk, Patch and Reboot are listed as senders that never call `create_job`. All three call it directly. quick-job-path.md:5 cites Troubleshooter v0.2.1, which no longer runs jobs. | Pick one model. Fix the provenance line. |
| I20 | `_shared/quick-job-path.md:53` (and copies) | Points to the Troubleshooter's `references/confirm-card.md`, which does not exist there. | Point to drmm-run-quick-job, or copy the file. |
| I21 | `drmm-device-troubleshooter/SKILL.md:308`; `trifecta-close-out-sweep/SKILL.md:125`, `:127` (+7) | Hand-offs go to `drmm-computer-lifecycle-planning`, `alert-to-ticket-pipeline` and `weekly-system-alignment`, which exist nowhere under ~/kaseya. | Remove them or mark them planned. Idea 1 above fills the first. |
| I22 | `trifecta-close-out-sweep/SKILL.md:65` | Note visibility isn't set. A batch of 20 notes may email customers. | Internal-only, and say so on the card. |
| I23 | `drmm-alert-noise-review/SKILL.md:58` | Site mode intersects account-wide filter sets with the site's devices. A partial set counts the missing devices as alive and not servers. | Mark the set partial and withhold the verdict. |
| I24 | 7 bumped SKILL.md frontmatter; their `references/example-output.md` | `last_updated` is still 2026-10-29 or 2026-11-18, but the banners say 2 Dec. The example banners lag behind the new versions. | Bump both. |
| I25 | `_tools/skillgen.py:182` | Dead `if ...: pass`. | Delete 2 lines. |
| I26 | `_tools/skillgen.py:82`, `:240` | `yq` lets C1 controls and lone surrogates through, which YAML rejects. A `../` in a spec name writes outside the quarter folder. The input is author-only, so the risk is low. | Optional: `json.dumps`. |
| I27 | `_tools/skillgen.py:256` | `json.dump(rules, open(...))` leaves the file handle open. | Use `with`. |
| I28 | 3 descriptions at 1,003 to 1,015 chars | Close to the 1,024 cap (verify the cap). | Keep new text in the body. |
| I29 | working tree | `_zips/` is untracked and not ignored. The `.gitignore` edit is uncommitted. | Commit the ignore or remove the zips. |

**Codex recommendation:** "block release and fix the Quick Job card's unescaped `sendPrompt` interpolation first".

**My read:** C1 to C5 are all in trifecta's write path. Trifecta hasn't run live and needs Autotask, so none of them has fired yet. They block turning on trifecta writes. They don't block merging this branch, whose diff only fixes docs. C6 matters only in a host that runs the card's script.
