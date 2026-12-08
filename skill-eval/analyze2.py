#!/usr/bin/env python3
from __future__ import annotations
import json
from collections import Counter, defaultdict
from pathlib import Path

RUNS = Path("/home/ubuntu/dev/kaseya/skill-eval/runs/2026-11-30")
OUT = RUNS / "analysis"
COLL = Path("/home/ubuntu/dev/kaseya/skill-eval/inputs/collection")


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def rel(path):
    try:
        return str(Path(path).relative_to(COLL))
    except Exception:
        return path


# ---- inspect failed validators in detail from raw reports ----
sec_incomplete_msgs = Counter()
sec_incomplete_skills = []
version_msgs = Counter()
version_skills = []
schema_high = []
passed = []
incomplete = []
failed = []
yaml_skills = []
desc_1024 = []

for p in sorted((RUNS / "tier1").rglob("skillevaluator-output-*.json")):
    d = load(p)
    r = rel(d.get("target_path") or "")
    st = d.get("overall_status")
    rec = {"skill": r, "status": st, "passed": d.get("overall_passed"), "errors": d.get("total_errors"), "warnings": d.get("total_warnings")}
    if st == "passed":
        passed.append(rec)
    elif st == "incomplete":
        incomplete.append(rec)
    else:
        failed.append(rec)

    for v in d.get("results") or []:
        name = v.get("validator")
        if name == "Security Scan":
            # capture skip/error details
            detail = {
                "skill": r,
                "passed": v.get("passed"),
                "status": v.get("status"),
                "summary": v.get("summary"),
                "incomplete_scans": v.get("incomplete_scans"),
                "skip_reason": v.get("skip_reason"),
                "findings": [
                    {
                        "severity": f.get("severity"),
                        "check": f.get("check_name"),
                        "message": f.get("message"),
                        "suggestion": f.get("suggestion"),
                        "metadata": f.get("metadata"),
                    }
                    for f in (v.get("findings") or [])
                ],
                "success_details": v.get("success_details"),
                "legacy": {k: v.get("legacy", {}).get(k) if isinstance(v.get("legacy"), dict) else None for k in ("error", "message", "stderr", "reason")} if isinstance(v.get("legacy"), dict) else v.get("legacy"),
            }
            # flatten any error-like strings
            blob = json.dumps(detail, default=str)
            if v.get("status") in {"incomplete", "error", "failed"} or v.get("passed") is False:
                # try to find an error message in findings
                msgs = []
                for f in v.get("findings") or []:
                    msgs.append(f"{f.get('severity')}: {f.get('check_name')}: {f.get('message')}")
                if not msgs:
                    msgs = [str(v.get("summary"))]
                    # also search common keys
                    for key in ("incomplete_scans", "success_details", "legacy"):
                        val = v.get(key)
                        if val:
                            msgs.append(f"{key}={val}")
                for m in msgs:
                    sec_incomplete_msgs[m[:300]] += 1
                sec_incomplete_skills.append({**detail, "msgs": msgs})
        if name == "Semantic Version Validation":
            if v.get("passed") is False or str(v.get("status")).lower() in {"fail", "failed"}:
                msgs = []
                for f in v.get("findings") or []:
                    msgs.append(f"{f.get('severity')}: {f.get('check_name')}: {f.get('message')}")
                if not msgs:
                    msgs = [str(v.get("summary"))]
                for m in msgs:
                    version_msgs[m[:300]] += 1
                version_skills.append({"skill": r, "status": v.get("status"), "msgs": msgs, "findings": v.get("findings")})
        if name == "Schema & Repository Governance":
            for f in v.get("findings") or []:
                if str(f.get("severity") or "").lower() == "high":
                    schema_high.append({"skill": r, "check": f.get("check_name"), "message": f.get("message"), "suggestion": f.get("suggestion")})
                    if "YAML" in (f.get("message") or ""):
                        yaml_skills.append(r)
                    if "1024" in (f.get("message") or ""):
                        desc_1024.append(r)

# write details
OUT.joinpath("security-scan-incomplete.json").write_text(json.dumps(sec_incomplete_skills, indent=2, default=str), encoding="utf-8")
OUT.joinpath("version-failures.json").write_text(json.dumps(version_skills, indent=2, default=str), encoding="utf-8")
OUT.joinpath("schema-high.json").write_text(json.dumps(schema_high, indent=2), encoding="utf-8")
OUT.joinpath("status-lists.json").write_text(
    json.dumps({"passed": passed, "incomplete": incomplete, "failed": failed}, indent=2),
    encoding="utf-8",
)

print("PASSED", len(passed))
for x in passed:
    print("  ", x)
print("INCOMPLETE", len(incomplete))
for x in incomplete:
    print("  ", x["skill"], "err", x["errors"], "warn", x["warnings"])
print("FAILED", len(failed))
for x in failed:
    print("  ", x["skill"], "err", x["errors"], "warn", x["warnings"])

print("\nSEC incomplete/fail message counts:")
for m, n in sec_incomplete_msgs.most_common(25):
    print(f"  {n:3d}  {m}")

print("\nVERSION message counts:")
for m, n in version_msgs.most_common(15):
    print(f"  {n:3d}  {m}")

print("\nSCHEMA HIGH", len(schema_high))
print("YAML skills", len(set(yaml_skills)))
for s in sorted(set(yaml_skills)):
    print("  YAML", s)
print("desc 1024", desc_1024)

# print one security incomplete full finding if any
if sec_incomplete_skills:
    print("\nSAMPLE SEC DETAIL keys/findings:")
    s0 = sec_incomplete_skills[0]
    print("skill", s0["skill"], "status", s0["status"], "n_findings", len(s0["findings"]))
    print(json.dumps({k: s0[k] for k in s0 if k != "findings"}, indent=2, default=str)[:2000])
    if s0["findings"]:
        print("finding0", json.dumps(s0["findings"][0], indent=2, default=str)[:2000])

# ---- similarity finding_groups ----
def parse_sim(label, path):
    d = load(path)
    print(f"\n==== SIM {label} status={d.get('overall_status')} passed={d.get('overall_passed')} errors={d.get('total_errors')} warnings={d.get('total_warnings')} sev={d.get('severity_counts')} ====")
    groups = d.get("finding_groups") or []
    print("finding_groups", len(groups))
    # summarize messages
    c = Counter()
    pairs = []
    for g in groups:
        msg = (g.get("message") or "")[:200]
        sev = g.get("severity")
        cat = g.get("category")
        chk = g.get("check_name")
        c[(sev, cat, chk, msg[:120])] += 1
        # extract pair-like metadata
        meta = g.get("metadata") or {}
        occs = g.get("occurrences") or []
        pairs.append(
            {
                "severity": sev,
                "category": cat,
                "check": chk,
                "message": g.get("message"),
                "suggestion": g.get("suggestion"),
                "occurrence_count": g.get("occurrence_count"),
                "metadata": meta,
                "occurrences": occs[:5],
                "skills": [s.get("name") if isinstance(s, dict) else s for s in (g.get("skills") or [])],
            }
        )
    print("pattern counts:")
    for k, n in c.most_common(20):
        print(f"  {n:3d}  {k}")
    # results findings
    for v in d.get("results") or []:
        print("validator", v.get("validator"), "status", v.get("status"), "passed", v.get("passed"), "n_findings", len(v.get("findings") or []), "summary", v.get("summary"))
    return pairs

fb_pairs = parse_sim("full-body", RUNS / "tier2/full-body/skillevaluator-similarity.json")
desc_pairs = parse_sim("descriptions", RUNS / "tier2/descriptions/skillevaluator-similarity.json")
OUT.joinpath("similarity-pairs-full-body.json").write_text(json.dumps(fb_pairs, indent=2, default=str), encoding="utf-8")
OUT.joinpath("similarity-pairs-descriptions.json").write_text(json.dumps(desc_pairs, indent=2, default=str), encoding="utf-8")

# print first 3 pair structures
print("\nFB pair0 keys/sample:")
if fb_pairs:
    print(json.dumps(fb_pairs[0], indent=2, default=str)[:2500])
    print("--- pair1 ---")
    if len(fb_pairs) > 1:
        print(json.dumps(fb_pairs[1], indent=2, default=str)[:1500])

# harness standalone
for name in ["claude-code-headless.json", "all-harnesses.json"]:
    p = RUNS / "harness" / name
    print(f"\n==== HARNESS FILE {name} exists={p.exists()} size={p.stat().st_size if p.exists() else 0} ====")
    if p.exists():
        h = load(p)
        print("type", type(h).__name__, "keys" if isinstance(h, dict) else "", list(h.keys())[:20] if isinstance(h, dict) else (f"len={len(h)}" if isinstance(h, list) else ""))

print("done")
