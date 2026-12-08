#!/usr/bin/env python3
"""Aggregate SkillEvaluator reports into a compact JSON summary. Read-only."""
from __future__ import annotations

import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

RUNS = Path("/home/ubuntu/dev/kaseya/skill-eval/runs/2026-11-30")
TIER1 = RUNS / "tier1"
OUT = RUNS / "analysis"
OUT.mkdir(parents=True, exist_ok=True)


def load_json(p: Path):
    with p.open(encoding="utf-8") as f:
        return json.load(f)


def latest_output(skill_dir: Path) -> Path | None:
    files = sorted(skill_dir.glob("skillevaluator-output-*.json"))
    return files[-1] if files else None


def walk(obj, acc):
    """Collect interesting keys by walking the tree once for schema discovery."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            acc[k] += 1
            if k not in ("content", "body", "text", "source") or not isinstance(v, (dict, list)):
                walk(v, acc)
    elif isinstance(obj, list):
        for i in obj[:50]:
            walk(i, acc)


# Discover one failed and one passed if possible; parse all.
skill_reports = []
for p in sorted(TIER1.rglob("skillevaluator-output-*.json")):
    # skip if in a strange place; expect .../tier1/<group>/.../<skill>/file.json
    rel = p.relative_to(TIER1)
    skill_reports.append(p)

print(f"found {len(skill_reports)} tier1 json reports")

# Print schema of first report (keys only, shallow)
if skill_reports:
    sample = load_json(skill_reports[0])
    print("TOP KEYS:", sorted(sample.keys()) if isinstance(sample, dict) else type(sample))
    if isinstance(sample, dict):
        for k, v in sample.items():
            t = type(v).__name__
            extra = ""
            if isinstance(v, dict):
                extra = " keys=" + ",".join(list(v.keys())[:30])
            elif isinstance(v, list):
                extra = f" len={len(v)}"
                if v and isinstance(v[0], dict):
                    extra += " item0=" + ",".join(list(v[0].keys())[:20])
            elif isinstance(v, str):
                extra = f" str[{len(v)}] {v[:80]!r}"
            else:
                extra = f" {v!r}"[:200]
            print(f"  {k}: {t}{extra}")

# Write a keys dump for the first report to help
if skill_reports:
    (OUT / "sample-keys.txt").write_text(
        json.dumps(
            {
                "path": str(skill_reports[0]),
                "keys": list(sample.keys()) if isinstance(sample, dict) else None,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

print("wrote", OUT / "sample-keys.txt")
