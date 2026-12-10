# 50 Skills Jira, version 3 (23 Nov 2026): what changed against v2

Paste-ready Markdown, like v2. Nothing was changed in Jira.

## Initiative RMM-31254
- New section "Skill drafts and Tasks": all 49 named Skills are drafted, one Task per Skill (49), and a table per release with Fix, Find and how many wait on requested tools.
- The Testing risk is corrected. v2 said the Q4 drafts were "tested on a test tenant"; none has run against a live tenant yet.

## Epics RMM-31255 (Q4), RMM-31351 (Q1 Phase 1), RMM-31352 (Q1 Phase 2)
- New section "Skill drafts and Tasks": ID, Skill, folder, draft version, kind, requested tools.
- "Technical specifications (To be completed by Engineering.)" is replaced by the Skill folder layout, the shared counting script and the run hand-over to Run Quick Job.
- Q4 Status: all 14 drafted. Disk Space Rescue, Patch Failure Recovery and Reboot Debt Finder still run the Quick Job path themselves and are moved to Run Quick Job in their Tasks.

## Tasks (new)
- `tasks-epic-*.md`: one card per Skill: what it does, state, tool dependencies, work to finish, acceptance criteria.
- `50-Skills-Tasks.csv`: the same 49 Tasks for import. Parent holds the Epic key (RMM-31255, RMM-31351, RMM-31352); labels `skills-50`, product, `find` or `fix`, release, `alpha-draft`. Test the import on a throwaway project first.

## For decision
- Password Hygiene Report (Q1B-IT-1) is drafted on password metadata only and never opens a password; the 29 Oct roadmap rule said no password Skills. Keep it in the 50 or swap it.
- Client Environment Review (Q1B-IT-2) overlaps the installed IT Glue overview Skills.
- Phase 1 has two Skills on today's tools in the drafts (Runaway Process Recovery, Security Agent Recovery); the Epic says three. The third is still to name.
- 9 Dec 2026: the fiftieth slot is filled. Q4-DR-6 is now Account Change and Activity Audit (Datto RMM, Find, proposed name), drafted at v0.1.0 in `q4-2026/drmm-account-change-and-activity-audit`. Its Task card is in `tasks-epic-q4-RMM-31255.md` and `50-Skills-Tasks.csv` (50 Tasks); create it in Jira under RMM-31255.
