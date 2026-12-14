#!/usr/bin/env python3
"""Count job runs and group job failures for Job and Automation Run Review. All counts come from here.

Input (stdin or a path): JSON
  params      bad_component_min_devices (3), bad_component_min_rate (0.5), repeat_min (2),
              stale_hours (24), match_seconds (120), now_ms (default: now)
  scope       text, echoed
  window      {"from": "YYYY-MM-DDTHH:MM:SSZ", "to": "..."}  the window asked of list_activity_logs
  pages       {"read": n, "complete": bool}  complete = the last page had no nextCursor
  activity    raw list_activity_logs rows: id, entity, category, action, date (SECONDS, float),
              hostname, site, actor, summary (JSON string, cut at ~200 chars with "…"), has_output
  job_status  raw get_job_status data objects: job_uid, job{status,dateCreated ms},
              results{deviceUid, jobDeploymentStatus, components[{name,status,has_stdout,has_stderr}]},
              stderr[{component, output}]   (only for job uids the user or a run result supplied)
  devices     [{device_uid, hostname, site, online, last_seen_ms}]  online flag now, for failing devices
Output: JSON {coverage, activity_counts, job_runs, outcomes, components, repeat_failures,
              failures_by_site, offline_failures, verdict}
"""
import json
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone

FAIL = ("fail", "error", "timeout", "cancel")
UNFINISHED = ("pending", "running", "scheduled", "active", "queued", "progress")
PAIR = re.compile(r'"([^"\\]+)":("(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?|true|false|null)(?=[,}])')
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
MAC = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")
SECRET = re.compile(r"(?i)\b(password|passwd|pwd|secret|token|api[_-]?key)\s*[:=]\s*\S+")


def iso(ms):
    if ms is None:
        return None
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    if not s:
        return None
    return int(datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() * 1000)


def row_ms(d):
    """Activity `date` is seconds (float). Accept ms too, in case the server changes."""
    if d is None:
        return None
    d = float(d)
    return int(d if d > 1e11 else d * 1000)


def parse_summary(s):
    """Keep only key/value pairs that survived the cut. Returns (fields, was_cut)."""
    if not isinstance(s, str):
        return {}, False
    cut = s.endswith("…") or s.endswith("...") or not s.rstrip().endswith("}")
    out = {}
    for k, v in PAIR.findall(s):
        try:
            out[k] = json.loads(v)
        except ValueError:
            pass
    return out, cut


def redact(text):
    text = IPV4.sub("[IP]", text)
    text = MAC.sub("[MAC]", text)
    return SECRET.sub(lambda m: m.group(1) + "=[redacted]", text)


def classify(job_status, deployment, comp_statuses):
    vals = [(deployment or "").lower()] + [(c or "").lower() for c in comp_statuses]
    if any(k in v for v in vals for k in FAIL):
        return "failed"
    if (deployment or "").lower() == "success":
        return "succeeded"
    js = (job_status or "").lower()
    if any(k in js for k in UNFINISHED):
        return "not finished"
    return "unclassified"


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {"bad_component_min_devices": 3, "bad_component_min_rate": 0.5, "repeat_min": 2,
         "stale_hours": 24, "match_seconds": 120, "now_ms": int(time.time() * 1000), **raw.get("params", {})}
    window = raw.get("window") or {}
    pages = raw.get("pages") or {}
    devices = {d.get("device_uid"): d for d in raw.get("devices") or [] if d.get("device_uid")}

    # --- activity rows ---
    rows = []
    by_entity, by_cat = Counter(), Counter()
    cut_count = 0
    for r in raw.get("activity") or []:
        f, cut = parse_summary(r.get("summary"))
        cut_count += cut
        ms = row_ms(r.get("date"))
        ent = (r.get("entity") or "unknown").upper()
        by_entity[ent] += 1
        by_cat[(r.get("category") or "unknown", r.get("action") or "unknown")] += 1
        if ent == "USER":
            continue  # counted only: user rows carry emails and source IPs
        rows.append({"ms": ms, "category": r.get("category"), "action": r.get("action"),
                     "hostname": r.get("hostname") or f.get("device.hostname"), "site": r.get("site"),
                     "device_uid": f.get("device.uid"), "deployment_id": f.get("job.deployment_id"),
                     "job_id": f.get("job.id"), "has_output": r.get("has_output"), "matched": False})
    times = [r["ms"] for r in rows if r["ms"] is not None]
    times += [row_ms(r.get("date")) for r in raw.get("activity") or [] if (r.get("entity") or "").upper() == "USER" and r.get("date") is not None]
    oldest, newest = (min(times), max(times)) if times else (None, None)
    w_from, w_to = parse_iso(window.get("from")), parse_iso(window.get("to"))
    complete = bool(pages.get("complete"))
    read_to = w_to if complete else newest
    hours_req = round((w_to - w_from) / 3600000, 1) if w_from and w_to else None
    hours_read = round((read_to - w_from) / 3600000, 1) if w_from and read_to else 0.0

    job_rows = [r for r in rows if r["category"] == "job"]

    # --- job outcomes from get_job_status ---
    outcomes = []
    unclassified = Counter()
    for js in raw.get("job_status") or []:
        job = js.get("job") or {}
        res = js.get("results") or {}
        dev_uid = res.get("deviceUid") or js.get("device_uid")
        created = job.get("dateCreated") or res.get("ranOn")
        comps = res.get("components") or []
        state = classify(job.get("status"), res.get("jobDeploymentStatus"), [c.get("status") for c in comps])
        if state == "unclassified":
            unclassified[(res.get("jobDeploymentStatus") or job.get("status") or "none")] += 1
        err = ""
        for e in js.get("stderr") or []:
            line = (e.get("output") or "").strip().splitlines()
            if line:
                err = redact(line[0])[:160]
                break
        match = None
        for r in job_rows:
            if r["device_uid"] == dev_uid and created and r["ms"] is not None and abs(r["ms"] - created) <= p["match_seconds"] * 1000:
                match = r
                break
        if match:
            match["matched"] = True
        dev = devices.get(dev_uid) or {}
        outcomes.append({"job_uid": js.get("job_uid") or job.get("uid"), "device_uid": dev_uid,
                         "hostname": dev.get("hostname") or (match or {}).get("hostname"),
                         "site": dev.get("site") or (match or {}).get("site"),
                         "created": iso(created), "job_status": job.get("status"),
                         "deployment_status": res.get("jobDeploymentStatus"), "outcome": state,
                         "components": [{"name": c.get("name"), "status": c.get("status"), "has_stderr": c.get("has_stderr")} for c in comps],
                         "first_error_line": err or None, "in_activity_log": bool(match)})

    # --- job runs from the activity log ---
    per_dev = {}
    for r in job_rows:
        k = r["device_uid"] or r["hostname"]
        d = per_dev.setdefault(k, {"hostname": r["hostname"], "device_uid": r["device_uid"], "site": r["site"], "job_rows": 0, "outcome_known": 0})
        d["job_rows"] += 1
        d["outcome_known"] += r["matched"]
    site_runs = Counter(r["site"] or "unknown" for r in job_rows)
    batches = Counter(r["ms"] // 1000 for r in job_rows if r["ms"] is not None)

    # --- failure grouping (outcomes only) ---
    comp = defaultdict(lambda: {"runs": 0, "fails": 0, "devs": set(), "on": set(), "off": set(), "sites": set(), "errors": Counter()})
    pair, fsite = Counter(), Counter()
    for o in outcomes:
        names = [c["name"] or "unknown" for c in o["components"]] or ["unknown"]
        for n in names:
            c = comp[n]
            c["runs"] += 1
            if o["outcome"] != "failed":
                continue
            c["fails"] += 1
            host = o["hostname"] or o["device_uid"]
            c["devs"].add(host)
            c["sites"].add(o["site"] or "unknown")
            online = (devices.get(o["device_uid"]) or {}).get("online")
            (c["off"] if online is False else c["on"]).add(host)
            c["errors"][o["first_error_line"] or "no error text"] += 1
            pair[(host, n)] += 1
        if o["outcome"] == "failed":
            fsite[o["site"] or "unknown"] += 1
    comps = []
    for name, c in comp.items():
        if not c["fails"]:
            continue
        rate = c["fails"] / c["runs"]
        if len(c["on"]) >= p["bad_component_min_devices"] and rate >= p["bad_component_min_rate"]:
            verdict = "Looks like the Component"
        elif len(c["off"]) >= max(1, len(c["devs"]) / 2):
            verdict = "Mostly offline devices"
        else:
            verdict = "Mixed or too few runs to say"
        comps.append({"component": name, "runs": c["runs"], "failures": c["fails"], "fail_rate": round(rate, 2),
                      "failing_devices": len(c["devs"]), "failing_sites": len(c["sites"]), "verdict": verdict,
                      "top_error": c["errors"].most_common(1)[0][0]})
    comps.sort(key=lambda r: (-r["failures"], r["component"]))
    repeats = sorted(({"hostname": h, "component": n, "failures": k} for (h, n), k in pair.items() if k >= p["repeat_min"]),
                     key=lambda r: (-r["failures"], r["hostname"]))

    stale_ms = p["stale_hours"] * 3600000
    offline, stale = [], []
    for o in outcomes:
        if o["outcome"] != "failed":
            continue
        d = devices.get(o["device_uid"]) or {}
        ls = d.get("last_seen_ms")
        item = {"hostname": o["hostname"], "device_uid": o["device_uid"], "online_now": d.get("online"),
                "last_seen_ms": ls, "last_seen": iso(ls),
                "last_seen_hours": round((p["now_ms"] - ls) / 3600000, 1) if ls else None}
        if d.get("online") is False and item not in offline:
            offline.append(item)
        elif d.get("online") and ls and p["now_ms"] - ls > stale_ms and item not in stale:
            stale.append(item)

    fails = sum(1 for o in outcomes if o["outcome"] == "failed")
    if not job_rows and not outcomes:
        verdict = {"code": "no_job_rows", "text": "No job runs found in the window read."}
    elif not outcomes:
        verdict = {"code": "outcomes_unknown", "text": "Job runs counted; outcomes not readable without a job uid."}
    elif fails:
        verdict = {"code": "failures", "text": "%d of %d jobs with a known outcome failed." % (fails, len(outcomes))}
    else:
        verdict = {"code": "no_failures", "text": "No failure among the %d jobs with a known outcome." % len(outcomes)}

    out = {
        "coverage": {
            "scope": raw.get("scope"), "window_requested": {"from": window.get("from"), "to": window.get("to"), "hours": hours_req},
            "window_read": {"from": window.get("from"), "to": iso(read_to), "hours": hours_read,
                            "oldest_row": iso(oldest), "newest_row": iso(newest)},
            "pages_read": pages.get("read"), "complete": complete,
            "rows_read": sum(by_entity.values()), "rows_by_entity": dict(by_entity),
            "summaries_cut": cut_count, "job_rows": len(job_rows),
            "job_rows_with_outcome": sum(r["matched"] for r in job_rows),
            "job_status_read": len(outcomes),
            "outcomes_not_in_activity_log": sum(1 for o in outcomes if not o["in_activity_log"]),
            "statuses_not_classified": dict(unclassified),
            "thresholds": {k: p[k] for k in ("bad_component_min_devices", "bad_component_min_rate", "repeat_min", "stale_hours")},
        },
        "activity_counts": [{"category": c, "action": a, "rows": n} for (c, a), n in sorted(by_cat.items(), key=lambda kv: (-kv[1], kv[0]))],
        "job_runs": {
            "by_device": sorted(per_dev.values(), key=lambda d: (-d["job_rows"], d["hostname"] or "")),
            "by_site": [{"site": s, "job_rows": n} for s, n in sorted(site_runs.items(), key=lambda kv: (-kv[1], kv[0]))],
            "batches": [{"time": iso(t * 1000), "devices": n} for t, n in sorted(batches.items()) if n > 1],
            "has_output_true": sum(1 for r in job_rows if r["has_output"] is True),
        },
        "outcomes": outcomes,
        "components": comps,
        "repeat_failures": repeats,
        "failures_by_site": [{"site": s, "failures": n} for s, n in sorted(fsite.items(), key=lambda kv: (-kv[1], kv[0]))],
        "offline_failures": offline,
        "stale_checkin_failures": stale,
        "verdict": verdict,
    }
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
