#!/usr/bin/env python3
"""Aggregate SkillEvaluator Tier 1 + Tier 2 reports into compact JSON."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

RUNS = Path("/home/ubuntu/dev/kaseya/skill-eval/runs/2026-11-30")
TIER1 = RUNS / "tier1"
OUT = RUNS / "analysis"
COLL = Path("/home/ubuntu/dev/kaseya/skill-eval/inputs/collection")
OUT.mkdir(parents=True, exist_ok=True)


def load_json(p: Path):
    with p.open(encoding="utf-8") as f:
        return json.load(f)


def rel_skill(target_path: str) -> str:
    try:
        return str(Path(target_path).relative_to(COLL))
    except Exception:
        return target_path


def compact_finding(f: dict) -> dict:
    occs = f.get("occurrences") or []
    locs = []
    for o in occs[:8]:
        if isinstance(o, dict):
            locs.append(
                {
                    "file": o.get("file") or o.get("path") or o.get("file_path"),
                    "line": o.get("line") or o.get("line_number"),
                    "check": o.get("check") or o.get("check_name"),
                }
            )
        else:
            locs.append({"raw": str(o)[:200]})
    return {
        "id": f.get("finding_id"),
        "category": f.get("category"),
        "severity": f.get("severity"),
        "check": f.get("check_name"),
        "message": (f.get("message") or "")[:400],
        "suggestion": (f.get("suggestion") or "")[:300],
        "occurrence_count": f.get("occurrence_count"),
        "locations": locs,
        "validators": f.get("validators"),
    }


def harness_summary(hc: dict) -> dict:
    # hc is path -> payload
    if not hc:
        return {}
    # may already be a single payload
    if "harnesses" in hc or "verdicts" in hc or "results" in hc:
        payload = hc
    else:
        payload = next(iter(hc.values())) if isinstance(hc, dict) else hc
    out = {"raw_keys": list(payload.keys()) if isinstance(payload, dict) else type(payload).__name__}
    if not isinstance(payload, dict):
        return out
    # Try common shapes
    items = payload.get("harnesses") or payload.get("results") or payload.get("verdicts")
    if isinstance(items, dict):
        out["by_harness"] = {
            k: {
                "verdict": v.get("verdict") or v.get("status") or v.get("result"),
                "findings": len(v.get("findings") or []),
            }
            if isinstance(v, dict)
            else v
            for k, v in items.items()
        }
    elif isinstance(items, list):
        out["by_harness"] = {}
        for v in items:
            if not isinstance(v, dict):
                continue
            name = v.get("harness") or v.get("name")
            out["by_harness"][name] = {
                "verdict": v.get("verdict") or v.get("status") or v.get("result"),
                "summary": (v.get("summary") or v.get("message") or "")[:240],
                "findings": [
                    {
                        "severity": f.get("severity"),
                        "message": (f.get("message") or f.get("title") or "")[:240],
                        "rule": f.get("rule") or f.get("id") or f.get("check"),
                    }
                    for f in (v.get("findings") or [])[:10]
                ],
            }
    # Keep a short dump of leftover useful fields
    for k in ("tally", "summary", "loaded", "degraded", "not_loaded", "notes"):
        if k in payload:
            out[k] = payload[k]
    return out


def validator_brief(v: dict) -> dict:
    findings = v.get("findings") or []
    blocking = []
    advisory = []
    for f in findings:
        sev = (f.get("severity") or "").lower()
        rec = {
            "severity": f.get("severity"),
            "check": f.get("check_name") or f.get("check"),
            "message": (f.get("message") or "")[:300],
            "suggestion": (f.get("suggestion") or "")[:200],
        }
        # also look at status/passed on finding
        if sev in {"critical", "high"} or f.get("blocking") or (f.get("level") in {"error", "failed"}):
            blocking.append(rec)
        else:
            advisory.append(rec)
    return {
        "validator": v.get("validator"),
        "description": v.get("description"),
        "passed": v.get("passed"),
        "status": v.get("status"),
        "skipped": v.get("skipped"),
        "skip_reason": v.get("skip_reason"),
        "incomplete_scans": v.get("incomplete_scans"),
        "summary": v.get("summary"),
        "finding_counts": v.get("finding_counts"),
        "n_findings": len(findings),
        "blocking_findings": blocking,
        "advisory_findings": advisory[:20],
        "gating": v.get("gating"),
    }


def parse_skill(data: dict, path: Path) -> dict:
    qs = data.get("quality_summary") or []
    quality = qs[0] if qs else {}
    results = [validator_brief(v) for v in (data.get("results") or [])]
    failed_validators = [
        r["validator"]
        for r in results
        if r.get("passed") is False or str(r.get("status") or "").lower() in {"fail", "failed", "error", "incomplete"}
    ]
    na_validators = [
        r["validator"]
        for r in results
        if str(r.get("status") or "").lower() in {"n/a", "na", "skipped", "not_applicable"} or r.get("skipped")
    ]
    # security-specific
    security_findings = []
    for v in data.get("results") or []:
        name = (v.get("validator") or "").lower()
        if "security" in name or "skillspector" in name or name in {"secrets detection", "pii scan", "unicode smuggling detection", "code risk analysis"}:
            for f in v.get("findings") or []:
                security_findings.append(
                    {
                        "validator": v.get("validator"),
                        "severity": f.get("severity"),
                        "check": f.get("check_name") or f.get("check") or f.get("rule_id"),
                        "message": (f.get("message") or "")[:400],
                        "suggestion": (f.get("suggestion") or "")[:300],
                        "file": (f.get("file") or (f.get("metadata") or {}).get("file")),
                    }
                )
    groups = [compact_finding(g) for g in (data.get("finding_groups") or [])]
    return {
        "report": str(path),
        "target_path": data.get("target_path"),
        "rel": rel_skill(data.get("target_path") or ""),
        "overall_passed": data.get("overall_passed"),
        "overall_status": data.get("overall_status"),
        "publication_status": data.get("publication_status"),
        "publication": data.get("publication"),
        "incomplete_scans": data.get("incomplete_scans"),
        "total_errors": data.get("total_errors"),
        "total_warnings": data.get("total_warnings"),
        "severity_counts": data.get("severity_counts"),
        "finding_counts": data.get("finding_counts"),
        "quality": {
            "score": quality.get("overall_score"),
            "grade": quality.get("grade"),
            "skill_type": quality.get("skill_type"),
            "skill_name": quality.get("skill_name"),
            "dimensions": quality.get("dimensions"),
        },
        "skills_field": data.get("skills"),
        "failed_validators": failed_validators,
        "na_validators": na_validators,
        "validators": results,
        "security_findings": security_findings,
        "finding_groups": groups,
        "top_issues": [
            {
                "message": (t.get("message") or "")[:300],
                "severity": t.get("severity"),
                "category": t.get("category"),
                "count": t.get("total_count"),
                "suggestion": (t.get("suggestion") or "")[:200],
            }
            for t in (data.get("top_issues") or [])
        ],
        "harness": harness_summary(data.get("harness_compatibility") or {}),
    }


# ---- parse all tier1 ----
skills = []
for p in sorted(TIER1.rglob("skillevaluator-output-*.json")):
    data = load_json(p)
    skills.append(parse_skill(data, p))

# Why first failure?
failed_examples = [s for s in skills if not s["overall_passed"]][:3]
passed_examples = [s for s in skills if s["overall_passed"]][:3]

# Aggregate counters
pass_n = sum(1 for s in skills if s["overall_passed"])
fail_n = len(skills) - pass_n
status_c = Counter(s["overall_status"] for s in skills)
failed_val_c = Counter()
for s in skills:
    for v in s["failed_validators"]:
        failed_val_c[v] += 1

# Finding tallies (all skills)
finding_key = Counter()
finding_examples = defaultdict(list)
sev_totals = Counter()
for s in skills:
    for g in s["finding_groups"]:
        key = (g.get("severity") or "?", g.get("category") or "?", g.get("check") or "?", (g.get("message") or "").split(":")[0][:160])
        finding_key[key] += 1
        if len(finding_examples[key]) < 5:
            finding_examples[key].append(s["rel"])
        sev_totals[g.get("severity") or "?"] += 1

# Security only
sec_key = Counter()
sec_rows = []
for s in skills:
    for f in s["security_findings"]:
        k = (f.get("validator"), f.get("severity"), f.get("check"), (f.get("message") or "")[:160])
        sec_key[k] += 1
        sec_rows.append({"skill": s["rel"], **f})

# Quality
grades = Counter((s["quality"].get("grade") or "?") for s in skills)
scores = [s["quality"].get("score") for s in skills if isinstance(s["quality"].get("score"), (int, float))]

# Validators fail reasons - look at blocking findings for failed validators
fail_reason = Counter()
for s in skills:
    if s["overall_passed"]:
        continue
    for v in s["validators"]:
        if v["validator"] in s["failed_validators"]:
            if v.get("blocking_findings"):
                for bf in v["blocking_findings"]:
                    fail_reason[(v["validator"], bf.get("severity"), (bf.get("message") or "")[:200])] += 1
            else:
                fail_reason[(v["validator"], v.get("status"), (str(v.get("summary") or v.get("skip_reason") or v.get("incomplete_scans") or "no-blocking-findings"))[:200])] += 1


def reason_table(counter, limit=80):
    rows = []
    for k, n in counter.most_common(limit):
        rows.append({"key": list(k) if isinstance(k, tuple) else k, "count": n})
    return rows


# ---- similarity ----
def parse_similarity(path: Path) -> dict:
    if not path.exists():
        return {"missing": str(path)}
    data = load_json(path)
    out = {"path": str(path), "top_keys": list(data.keys()) if isinstance(data, dict) else type(data).__name__}
    if not isinstance(data, dict):
        return out
    # dump shallow
    shallow = {}
    for k, v in data.items():
        if isinstance(v, dict):
            shallow[k] = {"type": "dict", "keys": list(v.keys())[:40]}
        elif isinstance(v, list):
            shallow[k] = {"type": "list", "len": len(v)}
            if v and isinstance(v[0], dict):
                shallow[k]["item0_keys"] = list(v[0].keys())
                shallow[k]["item0"] = {ik: (str(iv)[:200] if not isinstance(iv, (dict, list)) else type(iv).__name__) for ik, iv in list(v[0].items())[:20]}
        elif isinstance(v, str):
            shallow[k] = v[:200]
        else:
            shallow[k] = v
    out["shallow"] = shallow
    # Try to extract pairs from likely fields
    candidates = []
    for key in ("findings", "matches", "pairs", "results", "similarities", "duplicates", "items", "finding_groups", "top_issues"):
        val = data.get(key)
        if isinstance(val, list):
            candidates.append((key, val))
        elif isinstance(val, dict) and "findings" in val:
            candidates.append((key + ".findings", val["findings"]))
    out["candidate_lists"] = [c[0] for c in candidates]
    return out


sim_fb = parse_similarity(RUNS / "tier2/full-body/skillevaluator-similarity.json")
sim_desc = parse_similarity(RUNS / "tier2/descriptions/skillevaluator-similarity.json")

# Write skill table compact
table = []
for s in skills:
    table.append(
        {
            "skill": s["rel"],
            "passed": s["overall_passed"],
            "status": s["overall_status"],
            "quality_score": s["quality"].get("score"),
            "quality_grade": s["quality"].get("grade"),
            "errors": s["total_errors"],
            "warnings": s["total_warnings"],
            "severity_counts": s["severity_counts"],
            "failed_validators": s["failed_validators"],
            "na_validators": s["na_validators"],
            "incomplete_scans": s["incomplete_scans"],
            "publication_status": s["publication_status"],
            "top_high": [g for g in s["finding_groups"] if str(g.get("severity") or "").lower() in {"critical", "high"}],
            "security_findings": s["security_findings"],
            "top_issues": s["top_issues"][:8],
        }
    )

summary = {
    "n_reports": len(skills),
    "passed": pass_n,
    "failed": fail_n,
    "status_counts": dict(status_c),
    "grades": dict(grades),
    "score_min": min(scores) if scores else None,
    "score_max": max(scores) if scores else None,
    "score_avg": (sum(scores) / len(scores)) if scores else None,
    "failed_validators": dict(failed_val_c),
    "fail_reasons": reason_table(fail_reason, 100),
    "finding_patterns": [
        {
            "severity": k[0],
            "category": k[1],
            "check": k[2],
            "message_prefix": k[3],
            "count": n,
            "examples": finding_examples[k],
        }
        for k, n in finding_key.most_common(80)
    ],
    "severity_totals": dict(sev_totals),
    "security_patterns": [
        {"validator": k[0], "severity": k[1], "check": k[2], "message": k[3], "count": n}
        for k, n in sec_key.most_common(80)
    ],
}

(OUT / "tier1-skills.json").write_text(json.dumps(table, indent=2), encoding="utf-8")
(OUT / "tier1-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
(OUT / "tier1-failed-examples.json").write_text(json.dumps(failed_examples, indent=2), encoding="utf-8")
(OUT / "tier1-passed-examples.json").write_text(json.dumps(passed_examples, indent=2), encoding="utf-8")
(OUT / "similarity-schema-full-body.json").write_text(json.dumps(sim_fb, indent=2), encoding="utf-8")
(OUT / "similarity-schema-descriptions.json").write_text(json.dumps(sim_desc, indent=2), encoding="utf-8")
(OUT / "security-findings.json").write_text(json.dumps(sec_rows, indent=2), encoding="utf-8")

print("n", len(skills), "pass", pass_n, "fail", fail_n)
print("status", dict(status_c))
print("grades", dict(grades))
print("failed validators", dict(failed_val_c))
print("severity totals", dict(sev_totals))
print("top fail reasons:")
for k, n in fail_reason.most_common(15):
    print(f"  {n:3d}  {k}")
print("top finding patterns:")
for k, n in finding_key.most_common(15):
    print(f"  {n:3d}  {k}")
print("security patterns:")
for k, n in sec_key.most_common(15):
    print(f"  {n:3d}  {k}")
print("similarity fb keys", sim_fb.get("top_keys"), "lists", sim_fb.get("candidate_lists"))
print("similarity desc keys", sim_desc.get("top_keys"), "lists", sim_desc.get("candidate_lists"))
print("wrote", OUT)
