Fix YAML frontmatter in this skills-dev repo. Do not commit. Do not touch .env, _zips/, _backup-installed-*/, artifacts/, jira/, or anything outside this repo. Do not edit released plugins.

Goal
1) Generated Skills must get valid YAML frontmatter from the emitter, not from hand-edits of SKILL.md.
2) One over-long description must be shortened in its spec, then regenerated.
3) Hand-written Skills need only their frontmatter quoted.

A. Fix the emitter
In _tools/skillgen.py, `skill_md` currently emits:
  name: "%(name)s"          # already quoted
  description: %(desc)s     # NOT quoted — this is the bug
  compatibility: %(compat)s # also unquoted free text
Add a small helper (no new package dependency) that emits a single-line double-quoted YAML scalar: escape backslash, double quote, and newlines. Use it for description, compatibility, and any other free-text frontmatter value that is not already quoted in the template. Keep already-quoted keys as they are (name, version, dates, type, stage, execution, author).
_tools/q1common.py does not emit frontmatter; do not change it unless you find it actually writes YAML.

B. Shorten the rogue description
In _tools/spec_rogue.py, the `desc` is about 1080 characters. Shorten it to at most 1000 characters, keep the meaning: finds competing RMM/remote-access/tunnel tools on Datto RMM devices (account, site, or one device); separates migration leftovers the user names from unexpected tools; removes a tool from one device only after an exact preview and explicit yes; uses a bundled catalogue plus the customer's list; never flags Datto RMM or other Kaseya products; uses the account's uninstaller Components; counts come from a bundled script; use for leftover/competing agents; for a single app and version use drmm-software-finder. You may drop the long product-name list and the "Opens with a start-up note" sentence if needed. Do not change other spec fields.

C. Regenerate generated Skills
From the repo root, run:
  python3 _tools/skillgen.py spec_agent
  python3 _tools/skillgen.py spec_ai
  python3 _tools/skillgen.py spec_closeout
  python3 _tools/skillgen.py spec_dup
  python3 _tools/skillgen.py spec_edr
  python3 _tools/skillgen.py spec_itg1
  python3 _tools/skillgen.py spec_itg2
  python3 _tools/skillgen.py spec_jobs
  python3 _tools/skillgen.py spec_rogue
  python3 _tools/skillgen.py spec_stale
  python3 _tools/skillgen.py spec_triage
  python3 _tools/skillgen.py spec_win10
  python3 _tools/skillgen.py specs_q1_phase1
  python3 _tools/skillgen.py specs_q1_phase2
(skillgen imports the module name from _tools/; run from _tools or set PYTHONPATH so those commands work. The existing usage is `python3 skillgen.py spec_module_name` from the _tools folder.)

After regeneration, unexpected body or date changes are not acceptable (skillgen has a hard-coded TODAY=2026-10-29; some Skills are dated 2026-11-18 or 2026-11-23). Compare each regenerated file to the pre-change copy under /home/ubuntu/kaseya/skill-eval/pre-fix-snapshot-2026-11-30/. Keep the new quoted frontmatter (and the shortened rogue description, including any readme "What it does" text that comes from that desc). Restore last_updated, changelog dates, start-up banner dates, and any other body/reference/script differences that are not a result of YAML quoting or the rogue desc shorten. Do not revert the skillgen.py or spec_rogue.py fixes.

D. Hand-written Skills — frontmatter only
These are not generated (or are edited directly). Quote description and any other unquoted free-text frontmatter values (e.g. compatibility) so they are valid YAML. Do not change the body:
  q4-2026/drmm-run-quick-job
  q4-2026/drmm-device-troubleshooter
  q4-2026/drmm-disk-space-rescue-and-forecast
  q4-2026/drmm-patch-failure-recovery
  q4-2026/drmm-reboot-debt-finder
  q4-2026/drmm-morning-pulse
  q4-2026/drmm-alert-noise-review
  q4-2026/drmm-stale-and-ghost-devices
If any of those already have valid quoted frontmatter, leave them. Do not edit _shared/quick-job-path.md unless it has YAML frontmatter (it should not). Do not hand-edit generated SKILL.md files; those must come from skillgen.

E. Proof before you stop
- Every SKILL.md under q4-2026, q1-2027-phase-1, q1-2027-phase-2, backlog: frontmatter must yaml.safe_load to a dict, description must be a string of length <= 1024.
- Re-running all skillgen commands above must produce no further diff.
- git diff --stat should show _tools/skillgen.py, _tools/spec_rogue.py, generated Skill frontmatter (and rogue readme if the desc feeds it), and handwritten frontmatter only — not surprise body rewrites or date resets.
Print the yaml check results, git diff --stat, and any unexpected diffs you had to restore.
