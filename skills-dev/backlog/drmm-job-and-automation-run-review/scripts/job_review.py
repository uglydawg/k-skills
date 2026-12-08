#!/usr/bin/env python3
"""Group job failures for Job and Automation Run Review. Counts and classification come from here.

Input (stdin or a path): JSON {"params": {...}, "jobs": [...], "window": {"from_ms","to_ms"}}
  params  bad_component_min_devices (3), bad_component_min_rate (0.5), repeat_min (2)
  job     job_uid, component, hostname, site, status ("success"|"failed"|other), started_ms, error (short text|null),
          device_online_now (bool|null)
Output: JSON {"coverage", "components", "repeat_failures", "by_site", "offline_failures", "errors"}
"""
import json
import sys
from collections import Counter, defaultdict

FAIL = ("fail", "error", "timeout", "cancel")


def is_fail(j):
    return any(k in (j.get("status") or "").lower() for k in FAIL)


def main():
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {"bad_component_min_devices": 3, "bad_component_min_rate": 0.5, "repeat_min": 2, **raw.get("params", {})}
    jobs = raw["jobs"]
    comp = defaultdict(lambda: {"runs": 0, "fails": 0, "fail_devices": set(), "online_fail_devices": set(), "offline_fail_devices": set(), "errors": Counter(), "sites": set()})
    pair = Counter()
    by_site = Counter()
    errors = Counter()
    unknown_status = Counter()
    for j in jobs:
        c = comp[j.get("component") or "unknown"]
        c["runs"] += 1
        st = (j.get("status") or "").lower()
        if st != "success" and not is_fail(j):
            unknown_status[st or "none"] += 1
        if is_fail(j):
            c["fails"] += 1
            c["fail_devices"].add(j["hostname"])
            c["sites"].add(j.get("site") or "unknown")
            (c["offline_fail_devices"] if j.get("device_online_now") is False else c["online_fail_devices"]).add(j["hostname"])
            e = (j.get("error") or "no error text").strip()[:80]
            c["errors"][e] += 1
            errors[e] += 1
            pair[(j["hostname"], j.get("component") or "unknown")] += 1
            by_site[j.get("site") or "unknown"] += 1
    comps = []
    for name, c in comp.items():
        if not c["fails"]:
            continue
        rate = c["fails"] / c["runs"]
        online_devs = len(c["online_fail_devices"])
        if online_devs >= p["bad_component_min_devices"] and rate >= p["bad_component_min_rate"]:
            verdict = "Looks like the Component"
        elif len(c["offline_fail_devices"]) >= max(1, len(c["fail_devices"]) / 2):
            verdict = "Mostly offline devices"
        else:
            verdict = "Mixed or too few runs to say"
        comps.append({"component": name, "runs": c["runs"], "failures": c["fails"], "fail_rate": round(rate, 2),
                      "failing_devices": len(c["fail_devices"]), "failing_sites": len(c["sites"]), "verdict": verdict,
                      "top_error": c["errors"].most_common(1)[0][0]})
    comps.sort(key=lambda r: (-r["failures"], r["component"]))
    repeats = [{"hostname": h, "component": cn, "failures": n} for (h, cn), n in pair.items() if n >= p["repeat_min"]]
    repeats.sort(key=lambda r: (-r["failures"], r["hostname"]))
    off = sorted({j["hostname"] for j in jobs if is_fail(j) and j.get("device_online_now") is False})
    out = {"coverage": {"jobs_read": len(jobs), "failures": sum(c["failures"] for c in comps), "components_with_failures": len(comps),
                        "window": raw.get("window"), "statuses_not_classified": dict(unknown_status), "thresholds": {k: p[k] for k in ("bad_component_min_devices", "bad_component_min_rate", "repeat_min")}},
           "components": comps, "repeat_failures": repeats,
           "by_site": [{"site": s, "failures": n} for s, n in sorted(by_site.items(), key=lambda kv: (-kv[1], kv[0]))],
           "offline_failures": off,
           "errors": [{"error": e, "failures": n} for e, n in errors.most_common(10)]}
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
