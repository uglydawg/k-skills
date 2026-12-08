#!/usr/bin/env python3
from __future__ import annotations
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

RUNS = Path("/home/ubuntu/dev/kaseya/skill-eval/runs/2026-11-30")
OUT = RUNS / "analysis"
COLL = Path("/home/ubuntu/dev/kaseya/skill-eval/inputs/collection")
TIER1 = json.loads((OUT / "tier1-skills.json").read_text(encoding="utf-8"))
STATUS = json.loads((OUT / "status-lists.json").read_text(encoding="utf-8"))
SCHEMA_HIGH = json.loads((OUT / "schema-high.json").read_text(encoding="utf-8"))
VERSION = json.loads((OUT / "version-failures.json").read_text(encoding="utf-8"))
SEC_INC = json.loads((OUT / "security-scan-incomplete.json").read_text(encoding="utf-8"))
SEC_FIND = json.loads((OUT / "security-findings.json").read_text(encoding="utf-8"))
FB = json.loads((OUT / "similarity-pairs-full-body.json").read_text(encoding="utf-8"))
DESC = json.loads((OUT / "similarity-pairs-descriptions.json").read_text(encoding="utf-8"))


def loadj(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


# ---- Version failure messages ----
ver_msgs = Counter()
ver_skills = []
for v in VERSION:
    ver_skills.append(v["skill"])
    for m in v.get("msgs") or []:
        ver_msgs[m[:240]] += 1

# ---- Schema high grouped ----
schema_by_check = defaultdict(list)
for s in SCHEMA_HIGH:
    schema_by_check[s.get("check") or s.get("message", "")[:80]].append(s)

# ---- Security incomplete vs real findings ----
sec_incomplete_skills = []
sec_real = []
for s in SEC_INC:
    has_real = any(
        f.get("severity") in {"high", "critical", "medium", "low"} and f.get("message") and not str(f.get("message")).startswith("{")
        for f in s.get("findings") or []
    )
    # SkillSpector incomplete reason
    legacy = s.get("legacy") or {}
    reasons = []
    if isinstance(legacy, dict):
        for e in legacy.get("errors") or []:
            reasons.append(str(e)[:400])
    rec = {"skill": s["skill"], "status": s["status"], "incomplete_scans": s.get("incomplete_scans"), "reasons": reasons, "findings": s.get("findings")}
    if s["status"] == "incomplete" or s.get("incomplete_scans"):
        sec_incomplete_skills.append(rec)
    if s.get("findings"):
        sec_real.append(rec)

# Dedup security findings (exclude incomplete empty)
sec_by_skill = defaultdict(list)
for f in SEC_FIND:
    if f.get("message"):
        sec_by_skill[f["skill"]].append(f)

# ---- Similarity helpers ----
def pair_row(p):
    md = p.get("metadata") or {}
    return {
        "severity": p.get("severity"),
        "classification": md.get("classification") or p.get("check"),
        "score": md.get("score"),
        "a": md.get("entry_a"),
        "b": md.get("entry_b"),
        "path_a": md.get("path_a"),
        "path_b": md.get("path_b"),
        "message": p.get("message"),
    }


def interesting(pairs, min_score=None, classes=None, same_name_only=False, draft_vs_released=False, names=None):
    rows = []
    for p in pairs:
        r = pair_row(p)
        if r["score"] is None and r["message"]:
            m = re.search(r"score: ([0-9.]+)", r["message"])
            if m:
                r["score"] = float(m.group(1))
        if min_score is not None and (r["score"] is None or r["score"] < min_score):
            continue
        if classes and r["classification"] not in classes:
            continue
        if same_name_only and r["a"] != r["b"]:
            continue
        pa, pb = r.get("path_a") or "", r.get("path_b") or ""
        if draft_vs_released:
            kinds = {pa.split("/")[0], pb.split("/")[0]}
            if kinds != {"draft", "released"}:
                continue
        if names:
            if not (r["a"] in names or r["b"] in names or any(n in (pa + " " + pb) for n in names)):
                continue
        rows.append(r)
    rows.sort(key=lambda x: (-(x["score"] or 0), x.get("path_a") or "", x.get("path_b") or ""))
    return rows


same_name_desc = interesting(DESC, same_name_only=True)
same_name_fb = interesting(FB, same_name_only=True)
dvr_desc = interesting(DESC, draft_vs_released=True, min_score=0.75)
dvr_fb = interesting(FB, draft_vs_released=True, min_score=0.9)
crit_high_desc = interesting(DESC, classes={"EXACT_DUPLICATE", "HIGH_SIMILARITY", "NEAR_DUPLICATE"})
# also any desc with score >= 0.90
high_desc = interesting(DESC, min_score=0.90)
# expected overlap names
focus_names = [
    "drmm-morning-pulse",
    "drmm-alert-noise-review",
    "drmm-stale-and-ghost-devices",
    "itglue-client-environment-review",
    "itglue-organization-overview",
    "itglue-environment-review",
    "itglue-configuration-hygiene",
    "itglue-hygiene-check",
]
focus_desc = interesting(DESC, names=focus_names, min_score=0.75)
focus_fb = interesting(FB, names=focus_names, min_score=0.90)

# full-body may be noisy; report top exact/high between different names after filtering same-name
fb_diffname_exact = [r for r in interesting(FB, classes={"EXACT_DUPLICATE"}) if r["a"] != r["b"]]
fb_diffname_high = [r for r in interesting(FB, classes={"HIGH_SIMILARITY"}, min_score=0.95) if r["a"] != r["b"]]

# ---- Frontmatter sanity: read first 25 lines of each skill ----
yaml_issues = []
yara_contexts = []
anti_refusal_contexts = []
email_contexts = []


def frontmatter(text: str):
    if not text.startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    return parts[1], parts[2]


# unquoted colon in description detection
for skillmd in sorted(COLL.rglob("SKILL.md")):
    rel = str(skillmd.relative_to(COLL))
    text = skillmd.read_text(encoding="utf-8", errors="replace")
    fm, body = frontmatter(text)
    rec = {"skill": str(skillmd.parent.relative_to(COLL))}
    if fm is None:
        rec["issue"] = "no frontmatter"
        yaml_issues.append(rec)
        continue
    # crude: description line
    lines = fm.strip("\n").splitlines()
    rec["frontmatter_lines"] = lines[:20]
    # check version
    ver = None
    desc = None
    name = None
    for i, line in enumerate(lines):
        if line.startswith("version:"):
            ver = line.split(":", 1)[1].strip()
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip()
        if line.startswith("description:"):
            desc = line.split(":", 1)[1]
            # multiline?
            j = i + 1
            while j < len(lines) and (lines[j].startswith(" ") or lines[j].startswith("\t")):
                desc += "\n" + lines[j]
                j += 1
    rec["version"] = ver
    rec["name"] = name
    rec["description_len"] = len(desc.strip()) if desc else 0
    rec["description_preview"] = (desc or "")[:220]
    # If description is unquoted and contains ': ' it may break YAML
    if desc is not None:
        d = desc.strip()
        quoted = (d.startswith("'") and d.endswith("'")) or (d.startswith('"') and d.endswith('"'))
        rec["description_quoted"] = quoted
        if not quoted and ":" in d:
            rec["unquoted_colon"] = True
            yaml_issues.append(rec)
        elif rec["description_len"] > 1024:
            rec["too_long"] = True
            yaml_issues.append(rec)

    # YARA context: "disable security"
    for pat, bucket, window in [
        (r".{0,80}disable security.{0,80}", yara_contexts, 80),
        (r".{0,80}Never say that no.{0,80}", anti_refusal_contexts, 80),
        (r".{0,80}Never judge.{0,80}", anti_refusal_contexts, 80),
        (r".{0,80}jane@acme\.com.{0,80}", email_contexts, 80),
    ]:
        for m in re.finditer(pat, text, flags=re.I | re.S):
            bucket.append({"skill": rec["skill"], "snippet": " ".join(m.group(0).split())})

# quality table
table = []
for s in TIER1:
    table.append(
        {
            "skill": s["skill"],
            "status": s["status"],
            "passed": s["passed"],
            "grade": s["quality_grade"],
            "score": s["quality_score"],
            "errors": s["errors"],
            "warnings": s["warnings"],
            "failed_validators": s["failed_validators"],
            "high_findings": [f.get("message") for f in s.get("top_high") or []],
            "security": [
                f"{f.get('severity')}: {f.get('check')}: {f.get('message')}"
                for f in s.get("security_findings") or []
            ],
        }
    )

payload = {
    "counts": {
        "total": len(TIER1),
        "passed": len(STATUS["passed"]),
        "incomplete": len(STATUS["incomplete"]),
        "failed": len(STATUS["failed"]),
        "passed_skills": [x["skill"] for x in STATUS["passed"]],
        "incomplete_skills": [x["skill"] for x in STATUS["incomplete"]],
        "failed_skills": [x["skill"] for x in STATUS["failed"]],
    },
    "version_fail_count": len(ver_skills),
    "version_messages": ver_msgs.most_common(),
    "schema_high_checks": {k: [x["skill"] for x in vs] for k, vs in schema_by_check.items()},
    "unquoted_colon_or_long_desc_count": len(yaml_issues),
    "unquoted_colon_skills": [y["skill"] for y in yaml_issues if y.get("unquoted_colon")],
    "long_desc_skills": [y["skill"] for y in yaml_issues if y.get("too_long")],
    "yara_contexts": yara_contexts,
    "anti_refusal_contexts": anti_refusal_contexts,
    "email_contexts": email_contexts,
    "security_findings_by_skill": {k: v for k, v in sec_by_skill.items()},
    "similarity_description": {
        "same_name": same_name_desc,
        "draft_vs_released_ge_0.75": dvr_desc,
        "critical_or_high": crit_high_desc,
        "score_ge_0.90": high_desc,
        "focus": focus_desc,
    },
    "similarity_full_body": {
        "same_name": same_name_fb,
        "draft_vs_released_ge_0.90": dvr_fb[:40],
        "diffname_exact": fb_diffname_exact[:30],
        "diffname_high_ge_0.95": fb_diffname_high[:30],
        "focus_ge_0.90": focus_fb[:40],
        "n_pairs": len(FB),
    },
}

OUT.joinpath("summary-payload.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
OUT.joinpath("skill-table.json").write_text(json.dumps(table, indent=2), encoding="utf-8")

print("VERSION msgs:")
for m, n in ver_msgs.most_common():
    print(f"  {n:3d}  {m}")
print("schema high checks:")
for k, vs in schema_by_check.items():
    print(f"  {k}: {len(vs)}  e.g. {vs[0]['skill']} | {vs[0]['message'][:160]}")
print("unquoted colon", len([y for y in yaml_issues if y.get('unquoted_colon')]))
for y in yaml_issues:
    if y.get("unquoted_colon") or y.get("too_long"):
        print(" ", y["skill"], "len", y.get("description_len"), "quoted", y.get("description_quoted"), "preview:", y.get("description_preview"))
print("\nYARA contexts", len(yara_contexts))
for c in yara_contexts:
    print(" ", c)
print("\nAnti-refusal", anti_refusal_contexts)
print("\nEmails", email_contexts)
print("\nDESC same-name pairs", len(same_name_desc))
for r in same_name_desc:
    print(" ", r)
print("\nDESC crit/high", crit_high_desc)
print("\nDESC >=0.90", high_desc)
print("\nDESC focus")
for r in focus_desc:
    print(" ", r["classification"], r["score"], r["path_a"], "<->", r["path_b"])
print("\nDESC draft vs released", len(dvr_desc))
for r in dvr_desc:
    print(f"  {r['score']:.3f} {r['classification']} {r['path_a']} <-> {r['path_b']}")
print("done")
