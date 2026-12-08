#!/usr/bin/env python3
import json
from collections import Counter, defaultdict
from pathlib import Path

RUNS = Path("/home/ubuntu/dev/kaseya/skill-eval/runs/2026-11-30/harness")
OUT = Path("/home/ubuntu/dev/kaseya/skill-eval/runs/2026-11-30/analysis")

def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def summarize(data, label):
    # Expect harness_compatibility or a dict of path -> result
    if isinstance(data, dict) and "harness_compatibility" in data:
        data = data["harness_compatibility"]
    print(f"\n==== {label} type={type(data).__name__} ====")
    if isinstance(data, dict):
        print("top keys", list(data.keys())[:15])
        # maybe skills are keys (paths)
        first = next(iter(data.values())) if data else None
        if isinstance(first, dict):
            print("first-value keys", list(first.keys())[:20])
        # try to count verdicts
        verdicts = Counter()
    rows = []
    # Normalise to list of (skill, harness, verdict, findings)
    items = []
    if isinstance(data, dict):
        # could be path -> {harnesses: ...} or already a payload
        if any(k in data for k in ("harnesses", "results", "skills")) and not any("/" in k or k.startswith("draft") or k.startswith("released") or "collection" in k for k in data.keys()):
            items = [("COLLECTION_OR_PLUGIN", data)]
        else:
            items = list(data.items())
    elif isinstance(data, list):
        items = [(None, x) for x in data]

    by_harness_verdict = defaultdict(Counter)
    not_loaded = []
    degraded = []
    notes_c = Counter()

    def harvest(skill, payload):
        if not isinstance(payload, dict):
            return
        harnesses = payload.get("harnesses") or payload.get("results") or payload.get("by_harness")
        if isinstance(harnesses, dict):
            iterable = harnesses.items()
            def name_val(k,v):
                return k, v
        elif isinstance(harnesses, list):
            iterable = ((h.get("harness") or h.get("name"), h) for h in harnesses)
            def name_val(k,v):
                return k, v
        else:
            # payload itself may be one harness result or have verdicts at top
            if "verdict" in payload or "status" in payload:
                iterable = [(payload.get("harness") or "unknown", payload)]
            else:
                print("  unparsed payload keys", list(payload.keys())[:20], "skill", skill)
                return
        for hname, hval in iterable:
            if not isinstance(hval, dict):
                by_harness_verdict[hname][str(hval)] += 1
                continue
            verdict = (hval.get("verdict") or hval.get("status") or hval.get("result") or "").lower()
            by_harness_verdict[hname][verdict or "unknown"] += 1
            findings = hval.get("findings") or []
            rec = {
                "skill": skill,
                "harness": hname,
                "verdict": verdict,
                "summary": (hval.get("summary") or hval.get("message") or "")[:240],
                "findings": [
                    {
                        "severity": f.get("severity") if isinstance(f, dict) else None,
                        "rule": (f.get("rule") or f.get("id") or f.get("check")) if isinstance(f, dict) else None,
                        "message": ((f.get("message") or f.get("title") or str(f))[:240] if not isinstance(f, str) else f[:240]),
                    }
                    for f in findings[:12]
                ],
            }
            rows.append(rec)
            if verdict in {"not_loaded", "dropped", "rejected", "not loaded"}:
                not_loaded.append(rec)
            elif verdict in {"degraded"}:
                degraded.append(rec)
            for f in rec["findings"]:
                notes_c[(hname, verdict, f.get("rule"), (f.get("message") or "")[:120])] += 1

    for skill, payload in items:
        harvest(skill, payload)

    print("verdicts by harness:")
    for h, c in sorted(by_harness_verdict.items()):
        print(f"  {h}: {dict(c)}")
    print("not_loaded", len(not_loaded), "degraded", len(degraded))
    print("top finding patterns:")
    for k, n in notes_c.most_common(15):
        print(f"  {n:3d}  {k}")
    return {
        "label": label,
        "verdicts": {h: dict(c) for h, c in by_harness_verdict.items()},
        "not_loaded": not_loaded,
        "degraded": degraded[:50],
        "degraded_count": len(degraded),
        "finding_patterns": [
            {"harness": k[0], "verdict": k[1], "rule": k[2], "message": k[3], "count": n}
            for k, n in notes_c.most_common(40)
        ],
    }

results = {}
for name in [
    "claude-code-headless.json",
    "all-harnesses.json",
    "plugin-datto-rmm-claude-headless.json",
    "plugin-autotask-claude-headless.json",
    "plugin-itglue-claude-headless.json",
]:
    p = RUNS / name
    if not p.exists():
        print("MISSING", p)
        continue
    data = load(p)
    results[name] = summarize(data, name)

(OUT / "harness-summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
print("wrote harness-summary.json")
