"""Shared builder for the Q1 2027 Skill specs (drafted 23 Nov 2026). Used by specs_q1_phase1.py and specs_q1_phase2.py."""

DATE, DATE_H = "2026-11-23", "23 Nov 2026"

COMPAT = {
    "Datto RMM": "Requires the Datto RMM connector (drmm v0.4.0 tool set — the \"Datto RMM\" desktop extension or the datto-mcp remote server).",
    "Autotask": "Requires the Autotask connector (autotask-mcp tool set).",
    "IT Glue": "Requires the IT Glue connector (itglue-mcp tool set).",
    "Trifecta": "Requires the Datto RMM, Autotask and IT Glue connectors (drmm v0.4.0, autotask-mcp and itglue-mcp tool sets).",
}
TYPE = {"Datto RMM": "Datto RMM Skill", "Autotask": "Autotask Skill", "IT Glue": "IT Glue Skill", "Trifecta": "Trifecta Skill"}
SCOPE_DEFAULT = {
    "Datto RMM": "the whole account, or the sites the user names",
    "Autotask": "all open tickets the user can see, or the queues or companies the user names",
    "IT Glue": "all active organisations, or the ones the user names",
    "Trifecta": "required: all clients, one client, one user or one device",
}


def mk(sid, name, title, product, phase, kind, question, what, use, other, starting, tools, gather, reasoning,
       rules_json, sections, verdict, handoffs, never, gaps, example_lines, tool_status=None, params=None,
       scope=None, rules=None, entity="item", window=True, quit_extra="", does=None, ask=None, mode=None):
    """kind: 'find' (read only), 'run' (fixes handed to drmm-run-quick-job), 'ticket' (drafts; writes through guarded paths)."""
    quarter = "q1-2027-phase-1" if phase == 1 else "q1-2027-phase-2"
    p = [["`scope`", SCOPE_DEFAULT[product], "What the Skill reads. Ask if a required scope is missing."]]
    if window:
        p.append(["`window`", "7 days", "How far back to read. Stated in every answer."])
    p += (params or []) + [["`top`", "25", "Rows shown per table; the script says how many were left out."],
                           ["`timezone`", "the user's", "UTC if unknown, and say so."], ["`html`", "off", "On when the message contains the word `html`."]]
    rj = rules_json
    files = list(rj) if all(k.endswith(".json") for k in rj) else ["rules.json"]
    run_line = " ".join("`python3 scripts/tally.py --rules references/%s --data <rows>.json [--set name=value]`" % f for f in files)
    gather = list(gather) + ["**Count in code:** write the rows as JSON and run %s. Use its counts, groups, unknowns and top list as written; never recount." % run_line]
    out = ["```markdown", "# %s: [scope]" % title,
           "**[date time tz]** · %s[n of n %ss read]" % ("window [window] · " if window else "", entity), "",
           "## [🔴|🟠|🟢] [Verdict: %s]" % verdict, "[One or two sentences, numbers in **bold**, all from the script.]", ""]
    for head, cols in sections:
        out += ["## " + head, "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols), ""]
    out += ["## Not known", "[Items the script counted as unknown, with why: field missing, tool not available, read capped.]", "",
            "## Start with", "[One to three items from the script's top list, each with the field and value that put it there.]", "",
            "## Ask next", "[Two or three follow-up questions at this scope or the next one, as the user would type them.]", "",
            "---", "**Coverage:** %s v0.1.0 (alpha) · [n of n] %ss read · %s[tools not available yet] · [non-default parameters]" % (title, entity, "window [window] · " if window else ""),
            "```", "",
            "Rules: numbers only from the script; unknown is \"not known\", never zero; no secrets, passwords or UDF values. When `html` is on, deliver the same content as a styled page."]
    if kind == "run":
        out[-1] += " Each fix ends as a run request block for `drmm-run-quick-job`, one device per block."
    if kind == "ticket":
        out[-1] += " Drafts are shown in full before anything is written; the write goes through the guarded path after the technician's yes."
    ex = ["```", "%s v0.1.0 · last updated %s · %s · %s" % (title, DATE_H, mode or ("reads first, hands fixes to Run Quick Job" if kind == "run" else "drafts first, writes only after your yes" if kind == "ticket" else "read only"), product),
          "Developer note: very early alpha release by the Kaseya Automation Content Team. Check results before acting on them, and report anything odd.",
          "Starting: " + starting.replace("[n | all]", "all").replace("[a few | several]", "a few"), "Tip: say \"%s readme\" for the full guide and all parameters." % name, "```", ""] + example_lines
    sc = scope or ({"scope": "One of all clients, one client, one user or one device, stated at the top of every answer. Ask if it is missing.",
                     "other": "All clients → one client → one user or one device: run again at the next scope, carrying the question and the answer.",
                     "fixes": "A device fix happens only at one-device scope, through `drmm-run-quick-job`, after a technician's yes. A ticket change happens only at one-ticket scope, through `autotask-guarded-changes`, after a technician's yes. Scheduled runs are read only."}
                    if product == "Trifecta" else None)
    spec = dict(
        id=sid, name=name, title=title, product=product, quarter=quarter, date=DATE, date_human=DATE_H, script="tally.py",
        acts=kind in ("run", "ticket"), handoff_runs=kind == "run", ticket_writes=kind == "ticket",
        execution={"run": "reads; fixes handed to drmm-run-quick-job", "ticket": "drafts; guarded writes after approval", "find": "read only"}[kind],
        type=TYPE[product], compat=COMPAT[product] + " Python 3 for scripts/tally.py.",
        mode=mode or {"run": "reads first, hands fixes to Run Quick Job", "ticket": "drafts first, writes only after your yes", "find": "read only"}[kind],
        question=question,
        desc=("%s Opens with a start-up note (version, expected wait). %s A bundled script does every count and ranking, and unknown values are reported as not known, never as zero. "
              "Every answer states its scope, time window and coverage. Use this whenever %s. %s" % (what, {"run": "Every fix is handed to drmm-run-quick-job as a run request for one device, which waits for the technician's yes.", "ticket": "Drafts text from what was read; nothing is written until the technician approves the exact text and record.", "find": "Read only: it runs nothing and changes nothing."}[kind], use, other)),
        starting=starting, params=p, tools=tools, gather=gather, reasoning=reasoning, rules=rules or [],
        rules_json=rj, output="\n".join(out), handoffs=handoffs,
        quit="the connector cannot be reached; the scope cannot be resolved; a tool times out twice on the same call (then report what was read and say so)" + (quit_extra and "; " + quit_extra) + ".",
        changelog="Draft for %s (%s)." % (sid, "Q1 2027 Phase %d" % phase), does=does or what, never=never,
        ask=ask or ["`%s`" % name, "`%s` with a scope or window named in plain words" % name, "Add `html` for a styled page."],
        gaps=gaps, example="\n".join(ex), tool_status=tool_status, scope=sc,
    )
    return spec


def flag(fid, label, sev, field, op, value=None):
    c = {"field": field, "op": op}
    if value is not None:
        c["value"] = value
    return {"id": fid, "label": label, "severity": sev, "when": c}


def flag_all(fid, label, sev, *conds):
    return {"id": fid, "label": label, "severity": sev, "when": {"all": [dict(field=f, op=o, **({"value": v} if v is not None else {})) for f, o, v in conds]}}


def rules(entity, flags, group_by=None, carry=None, key="id", label="name", rank=None, defaults=None):
    r = {"entity": entity, "key": key, "label": label, "flags": flags, "top": "$top", "defaults": dict({"top": 25}, **(defaults or {}))}
    if group_by:
        r["group_by"] = group_by
    if carry:
        r["carry"] = carry
    r["rank"] = rank or [{"field": "flag_score", "dir": "desc"}, {"field": "label", "dir": "asc"}]
    return r
