#!/usr/bin/env python3
"""Build the Jira v3 package for the 50 Skills Initiative (23 Nov 2026).

Reads the v2 Jira drafts in ~/Downloads and the Skill folders in skills-dev, writes skills-dev/jira/:
  01-initiative-RMM-31254.md, 02..04 Epics v3, tasks-<epic>.md, 50-Skills-Tasks.csv, CHANGES.md
Run: python3 _tools/build_jira.py
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
DL = os.path.normpath(os.path.join(ROOT, ".."))
OUT = os.path.join(ROOT, "jira")
sys.path.insert(0, HERE)
import specs_q1_phase1, specs_q1_phase2  # noqa: E402

EPIC = {"Q4": ("RMM-31255", "q4-2026", "02-epic-q4-RMM-31255"), "Q1A": ("RMM-31351", "q1-2027-phase-1", "03-epic-q1-phase1-RMM-31351"),
        "Q1B": ("RMM-31352", "q1-2027-phase-2", "04-epic-q1-phase2-RMM-31352")}
Q4 = [("Q4-AT-1", "Ticket Triage and Routing", "autotask-ticket-triage-and-routing", "Autotask", "Find"),
      ("Q4-AT-2", "Stale and Waiting Ticket Sweep", "autotask-stale-and-waiting-ticket-sweep", "Autotask", "Find"),
      ("Q4-AT-3", "Repeat Contact and Duplicate Ticket Finder", "autotask-repeat-contact-and-duplicate-ticket-finder", "Autotask", "Find"),
      ("Q4-IT-1", "Documentation Coverage League", "itglue-documentation-coverage-league", "IT Glue", "Find"),
      ("Q4-IT-2", "Configuration Hygiene", "itglue-configuration-hygiene", "IT Glue", "Find"),
      ("Q4-DR-1", "Disk Space Rescue and Forecast", "drmm-disk-space-rescue-and-forecast", "Datto RMM", "Fix"),
      ("Q4-DR-2", "Patch Failure Recovery", "drmm-patch-failure-recovery", "Datto RMM", "Fix"),
      ("Q4-DR-3", "Reboot Debt Finder", "drmm-reboot-debt-finder", "Datto RMM", "Fix"),
      ("Q4-DR-4", "Run Quick Job", "drmm-run-quick-job", "Datto RMM", "Fix"),
      ("Q4-DR-5", "Device Troubleshooter", "drmm-device-troubleshooter", "Datto RMM", "Fix"),
      ("Q4-DR-6", "Account Change and Activity Audit", "drmm-account-change-and-activity-audit", "Datto RMM", "Find"),
      ("Q4-DR-7", "Morning Operations Pulse", "drmm-morning-pulse", "Datto RMM", "Find"),
      ("Q4-DR-8", "Alert Noise Review", "drmm-alert-noise-review", "Datto RMM", "Find"),
      ("Q4-DR-9", "Stale and Ghost Device Finder", "drmm-stale-and-ghost-devices", "Datto RMM", "Find"),
      ("Q4-TF-1", "Close-out Sweep", "trifecta-close-out-sweep", "Trifecta", "Find")]
Q4_EXTRA = {
    "Q4-DR-1": "Align with Run Quick Job: hand each fix to `drmm-run-quick-job` as a run request instead of running the Quick Job path itself (v0.2.0), so approval and audit are built once.",
    "Q4-DR-2": "Align with Run Quick Job: hand each fix to `drmm-run-quick-job` as a run request (v0.2.0).",
    "Q4-DR-3": "Align with Run Quick Job: hand each reboot to `drmm-run-quick-job` as a run request (v0.2.0).",
    "Q4-DR-4": "Settle approval and audit with the MCP team: who is recorded as the actor, where the run is recorded, what a failed run leaves behind.",
    "Q4-AT-1": "Reconcile with Kaseya's Ticket Triage Digital Specialist (hand off or extend).",
    "Q4-IT-1": "Reconcile with Kaseya Assist gap detection planned for Q4 2026.",
    "Q4-DR-7": "Reconcile the name and scope with RMM-30275 to RMM-30277.",
    "Q4-DR-8": "Reconcile the name and scope with RMM-30275 to RMM-30277.",
    "Q4-DR-9": "Reconcile the name and scope with RMM-30275 to RMM-30277.",
    "Q4-TF-1": "Move to the scope pattern (SR-1.10): scope statement, Start with, Ask next, hand-over.",
}
CONFIRMED = {"Q4-AT-1", "Q4-AT-2", "Q4-AT-3", "Q4-IT-1", "Q4-IT-2", "Q4-DR-1", "Q4-DR-2", "Q4-DR-3", "Q4-DR-4", "Q4-DR-5", "Q4-TF-1",
             "Q1A-AT-1", "Q1A-DR-1", "Q1A-TF-1", "Q1B-AT-1", "Q1B-AT-2", "Q1B-TF-1", "Q1B-TF-2"}


def frontmatter(folder):
    t = open(os.path.join(folder, "SKILL.md")).read()
    ver = re.search(r'version:\s*"?([\d.]+)', t).group(1)
    desc = re.search(r"^description:\s*(.*)$", t, re.M).group(1).strip().strip('"')
    first = re.split(r"(?<=\.)\s", desc, maxsplit=1)[0]
    scripts = sorted(os.listdir(os.path.join(folder, "scripts"))) if os.path.isdir(os.path.join(folder, "scripts")) else []
    return ver, first, scripts


def collect():
    items = []
    for sid, title, name, product, typ in Q4:
        folder = os.path.join(ROOT, name.split("-")[0], name)
        ver, first, scripts = frontmatter(folder)
        items.append(dict(id=sid, title=title, name=name, product=product, type=typ, epic="Q4", version=ver, what=first, scripts=scripts,
                          tool_status=[], kind="run" if typ == "Fix" else "find", extra=Q4_EXTRA.get(sid)))
    for mod, ep in ((specs_q1_phase1, "Q1A"), (specs_q1_phase2, "Q1B")):
        for s in mod.SPECS:
            folder = os.path.join(ROOT, s["name"].split("-")[0], s["name"])
            ver, first, scripts = frontmatter(folder)
            kind = "run" if s.get("handoff_runs") else "ticket" if s.get("ticket_writes") else "find"
            items.append(dict(id=s["id"], title=s["title"], name=s["name"], product=s["product"], type="Fix" if kind == "run" else "Find", epic=ep,
                              version=ver, what=first, scripts=scripts, tool_status=s.get("tool_status") or [], kind=kind, extra=None))
    assert len(items) == 49, len(items)
    return items


def criteria(it):
    ac = [
        "Given the Skill is installed, when it starts, then the start-up note names the Skill, the version and the word alpha before the first tool call",
        "Given a run on the test tenant, when the answer is shown, then every count and ranking comes from the bundled script and the Coverage line states the scope, the time window and how much was read",
        "Given a value the tools do not return, when the answer is built, then it says not known and never shows zero",
        "Given the word readme in the request, when the Skill runs, then it shows the guide and calls no tool",
    ]
    if it["kind"] == "run":
        ac.append("Given a fix is proposed, when it is handed over, then it is a run request for one device to `drmm-run-quick-job`, and nothing runs before the technician's yes" if it["id"] != "Q4-DR-4"
                  else "Given a run request, when it is processed, then the six steps run in order, the preview names device, Component and variables, and nothing runs before the technician's yes")
    if it["kind"] == "ticket":
        ac.append("Given a draft, when the technician has not approved the exact text and ticket, then nothing is written to Autotask")
    if it["product"] == "Trifecta":
        ac.append("Given any answer, when it is shown, then it states one scope (all clients, one client, one user or one device) and ends with Start with and Ask next")
    for need, today, until in it["tool_status"]:
        ac.append("Given %s is not available, when the Skill runs, then it does what its Tool status says (%s) and names the gap in the Coverage line" % (need, until.rstrip(".")))
    ac.append("Given the usage meter on the MCP server, when the Skill runs, then the run is recorded with the Skill ID and success or failure")
    return ac


def task_md(it):
    folder = "%s/%s" % (it["name"].split("-")[0], it["name"])
    lines = ["#### %s %s" % (it["id"], it["title"]),
             "**Epic:** %s · **Product:** %s · **Type:** %s · **Name status:** %s · **Skill folder:** `%s` · **Draft:** v%s alpha" % (
                 EPIC[it["epic"]][0], it["product"], it["type"], "Confirmed" if it["id"] in CONFIRMED else "Proposed", folder, it["version"]), "",
             "**What it does.** " + it["what"], "",
             "**State.** Drafted as a very early alpha (v%s). %s Not yet run against a live tenant." % (it["version"],
                 ("Bundled script: %s." % ", ".join("`%s`" % x for x in it["scripts"])) if it["scripts"] else "No bundled script."), ""]
    if it["tool_status"]:
        lines += ["**Tool dependencies.**"] + ["- %s: %s. Until then: %s." % (a, b.rstrip("."), c.rstrip(".")) for a, b, c in it["tool_status"]] + [""]
    else:
        lines += ["**Tool dependencies.** None: runs on today's tools.", ""]
    todo = ["Review the draft with the Skill owner; confirm the name" + ("" if it["id"] in CONFIRMED else " (proposed)") + " and Find or Fix.",
            "Run on the test tenant; check the field names the Skill expects against the connector's output and fix the rules or script.",
            "Run the readme, a normal question, an empty scope and a tool timeout; record the results.",
            "Publish as alpha once the acceptance criteria pass."]
    if it["extra"]:
        todo.insert(1, it["extra"])
    lines += ["**Work to finish.**"] + ["%d. %s" % (i, t) for i, t in enumerate(todo, 1)] + ["", "**Acceptance criteria**"] + ["- " + a for a in criteria(it)] + [""]
    return "\n".join(lines)


def edit_initiative(t, items):
    t = t.replace("* **Testing:** 12 of the 14 Q4 Skills are drafted as very early alpha and tested on a test tenant. Live tenant verification is still required.",
                  "* **Testing:** all 49 named Skills are drafted as very early alpha (14 Q4, 17 Q1 Phase 1, 18 Q1 Phase 2). None has run against a live tenant yet; a run on the test tenant is the first acceptance test in each Skill's Task.")
    add = ("\n### Skill drafts and Tasks (version 3, 23 Nov 2026)\n\n"
           "Every named Skill now exists as a draft (v0.1.0 or later, stage alpha) in the Skills repository, with one Jira Task per Skill under its Epic (49 Tasks). "
           "The 35 Q1 2027 drafts share one counting script (`_shared/scripts/tally.py`) and a rules file per Skill, so every count, ranking and total comes from code, and a value the tools do not return is reported as not known, never as zero. "
           "Each Q1 draft has a Tool status section: what it needs, whether that exists today, and what the Skill does until it does. No draft calls a tool the connector does not list.\n\n"
           "| Release | Skills drafted | Tasks | Fix | Find | Waiting on requested tools |\n| --- | --- | --- | --- | --- | --- |\n")
    for ep in ("Q4", "Q1A", "Q1B"):
        sub = [i for i in items if i["epic"] == ep]
        add += "| %s (%s) | %d | %d | %d | %d | %d |\n" % ({"Q4": "Q4 2026", "Q1A": "Q1 2027 Phase 1", "Q1B": "Q1 2027 Phase 2"}[ep], EPIC[ep][0], len(sub), len(sub),
                                                         sum(i["type"] == "Fix" for i in sub), sum(i["type"] == "Find" for i in sub), sum(bool(i["tool_status"]) for i in sub))
    add += "\nThe open fiftieth slot has no draft and no Task until it is chosen.\n"
    t = t.replace("\n### Roadmap highlights", add + "\n### Roadmap highlights", 1)
    return t


TECH = """### Technical specifications

Every Skill is a folder in the Skills repository (`skills-dev/`):

* `SKILL.md`: frontmatter (name, description, version, last_updated, stage alpha, execution, compatibility), start-up note, rules, parameters, tools, data gathering, reasoning, Tool status, Scope and hand-over (Trifecta), output template, hand-offs, quit conditions, changelog.
* `references/`: `readme-guide.md`, `known-gaps.md`, `example-output.md`, and `rules.json` (or one rules file per entity) for the counting script; `run-request.md` for Fix Skills.
* `scripts/tally.py`: the shared counting script (copy of `_shared/scripts/tally.py`, v0.1.0). It flags, groups and ranks rows by the rules file, counts a missing value as unknown, and takes run parameters (`--set name=value`) with defaults from the rules file.
* Fix Skills never call `create_job`. They hand a run request for one device to Run Quick Job (Q4-DR-4), which previews and waits for the technician's yes. Ticket changes go through the guarded Autotask change path, one ticket per approval.
* Drafts are generated from specs (`_tools/specs_q1_phase1.py`, `_tools/specs_q1_phase2.py`) with `_tools/skillgen.py`; edit the spec and regenerate rather than editing the generated files.
"""


def edit_epic(t, ep, items):
    sub = [i for i in items if i["epic"] == ep]
    table = ("\n### Skill drafts and Tasks (version 3, 23 Nov 2026)\n\n"
             "Each Skill below is drafted in the Skills repository and has one Task in this Epic (`50-Skills-Tasks.csv`).\n\n"
             "| ID | Skill | Folder | Draft | Kind | Requested tools |\n| --- | --- | --- | --- | --- | --- |\n")
    for i in sub:
        table += "| %s | %s | `%s/%s` | v%s | %s | %s |\n" % (i["id"], i["title"], i["name"].split("-")[0], i["name"], i["version"],
                                                       {"run": "Fix, through Run Quick Job" if i["id"] != "Q4-DR-4" else "Fix, the one place that runs", "ticket": "Find, drafts a ticket write", "find": "Find"}[i["kind"]],
                                                       "; ".join(a for a, _, _ in i["tool_status"]) or "none")
    t = t.replace("\n### Scope", table + "\n### Scope", 1)
    t = re.sub(r"### Technical specifications\n\n\(To be completed by Engineering\.\)\n", TECH, t)
    if ep == "Q4":
        t = t.replace("12 of the 14 Skills are drafted as very early alpha. The three Autotask Skills are next, then testing on a test tenant. Three Skills have no owner yet.",
                      "All 14 Skills are drafted as very early alpha. None has run against a live tenant; that is the first acceptance test in each Task. Three Skills have no owner yet. Disk Space Rescue, Patch Failure Recovery and Reboot Debt Finder still run the Quick Job path themselves; their Tasks move them to hand run requests to Run Quick Job.")
    return t


def main():
    os.makedirs(OUT, exist_ok=True)
    items = collect()
    src = {"init": "jira-1-initiative-RMM-31254-v2.md", "Q4": "jira-2-epic-q4-RMM-31255-v2.md", "Q1A": "jira-3-epic-q1-phase1-RMM-31351-v2.md", "Q1B": "jira-4-epic-q1-phase2-RMM-31352-v2.md"}
    open(os.path.join(OUT, "01-initiative-RMM-31254.md"), "w").write(edit_initiative(open(os.path.join(DL, src["init"])).read(), items))
    for ep in ("Q4", "Q1A", "Q1B"):
        open(os.path.join(OUT, EPIC[ep][2] + ".md"), "w").write(edit_epic(open(os.path.join(DL, src[ep])).read(), ep, items))
        sub = [i for i in items if i["epic"] == ep]
        open(os.path.join(OUT, "tasks-%s.md" % EPIC[ep][2][3:]), "w").write(
            "# Tasks for %s: one per Skill (%d)\n\nVersion 3, 23 Nov 2026. Paste each card into a Task under the Epic, or import `50-Skills-Tasks.csv`.\n\n" % (EPIC[ep][0], len(sub))
            + "\n".join(task_md(i) for i in sub))
    with open(os.path.join(OUT, "50-Skills-Tasks.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Issue Type", "Summary", "Description", "Acceptance Criteria", "Parent", "Labels", "Labels", "Labels", "Labels", "Labels", "Component/s"])
        for i in items:
            body = task_md(i).split("**Acceptance criteria**")[0]
            body = re.sub(r"^#### .*\n", "", body)
            body = re.sub(r"\*\*(.+?)\*\*", r"*\1*", body).replace("`", "")
            body = re.sub(r"^- ", "* ", body, flags=re.M)
            ac = "\n".join("* " + a.replace("`", "") for a in criteria(i))
            w.writerow(["Task", "%s %s" % (i["id"], i["title"]), body.strip(), ac, EPIC[i["epic"]][0], "skills-50", i["product"].lower().replace(" ", "-"),
                        i["type"].lower(), EPIC[i["epic"]][1], "alpha-draft", i["product"]])
    print("items", len(items), "->", OUT)


if __name__ == "__main__":
    main()
