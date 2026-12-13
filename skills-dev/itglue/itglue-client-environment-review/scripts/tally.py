#!/usr/bin/env python3
"""Shared counting script for Kaseya Automation Content Team Skills (v0.1.0, very early alpha, 23 Nov 2026).

The Skill gathers rows with its connectors, writes them as JSON, and runs:

    python3 scripts/tally.py --rules references/rules.json --data rows.json [--now 2026-11-23T08:00:00Z]

`rules.json` (one per Skill) says which rows are flagged and how they are grouped and ranked:

    {
      "entity": "device",                      # what one row is
      "key": "id", "label": "name",            # row id and display name
      "group_by": "site",                      # optional: count per group
      "flags": [                               # each flag is one finding
        {"id": "unencrypted", "label": "Not encrypted", "severity": "high",
         "when": {"field": "encrypted", "op": "eq", "value": false}}
      ],
      "rank": [{"field": "flag_score", "dir": "desc"}, {"field": "name", "dir": "asc"}],
      "top": 25,
      "sum": "hours"                           # optional: total this field over all rows and over flagged rows
    }

Operators: eq, ne, lt, lte, gt, gte, in, not_in, contains, not_contains, missing, present,
older_than_days, newer_than_days, version_lt, version_gte, all (list of conditions), any (list of conditions).

Run parameters: a value written as "$name" is filled from `--set name=value` (comma-separated values
become a list; numbers and true/false are converted), else from the rules file's "defaults". A "$name"
with no value at all stops the run.

Rules the script keeps, so the model never has to:
- A row whose field is missing or null is counted as **unknown** for that flag, never as a pass or a fail.
- Every count comes from here; the model only reads the output.
- Severity weights: high 3, medium 2, low 1. flag_score is the sum over a row's flags.
"""
import argparse
import json
import sys
from datetime import datetime, timezone

WEIGHT = {"high": 3, "medium": 2, "low": 1}
UNKNOWN = object()


def parse_time(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v / 1000 if v > 1e11 else v, tz=timezone.utc)
    s = str(v).replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def version_tuple(v):
    out = []
    for part in str(v).replace("-", ".").split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        if digits == "":
            break
        out.append(int(digits))
    return tuple(out) or None


def convert(text):
    if "," in text:
        return [convert(x.strip()) for x in text.split(",") if x.strip()]
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return text


def fill(obj, params):
    if isinstance(obj, dict):
        return {k: fill(v, params) for k, v in obj.items()}
    if isinstance(obj, list):
        return [fill(v, params) for v in obj]
    if isinstance(obj, str) and obj.startswith("$"):
        name = obj[1:]
        if name not in params:
            sys.exit("rules need --set %s=..." % name)
        return params[name]
    return obj


def get(row, field):
    cur = row
    for part in field.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def test(row, cond, now):
    """True, False or UNKNOWN."""
    if "all" in cond or "any" in cond:
        parts = [test(row, c, now) for c in cond.get("all") or cond.get("any")]
        if "all" in cond:
            if any(p is False for p in parts):
                return False
            return UNKNOWN if any(p is UNKNOWN for p in parts) else True
        if any(p is True for p in parts):
            return True
        return UNKNOWN if any(p is UNKNOWN for p in parts) else False
    op, val = cond["op"], cond.get("value")
    v = get(row, cond["field"])
    if op == "missing":
        return v is None or v == "" or v == []
    if op == "present":
        return not (v is None or v == "" or v == [])
    if v is None:
        return UNKNOWN
    if op in ("older_than_days", "newer_than_days"):
        t = parse_time(v)
        if t is None:
            return UNKNOWN
        age = (now - t).total_seconds() / 86400
        return age > val if op == "older_than_days" else age <= val
    if op in ("version_lt", "version_gte"):
        a, b = version_tuple(v), version_tuple(val)
        if a is None or b is None:
            return UNKNOWN
        return a < b if op == "version_lt" else a >= b
    if op == "eq":
        return v == val
    if op == "ne":
        return v != val
    if op in ("lt", "lte", "gt", "gte"):
        try:
            a, b = float(v), float(val)
        except (TypeError, ValueError):
            return UNKNOWN
        return {"lt": a < b, "lte": a <= b, "gt": a > b, "gte": a >= b}[op]
    if op == "in":
        return v in val
    if op == "not_in":
        return v not in val
    if op in ("contains", "not_contains"):
        hay = " ".join(map(str, v)) if isinstance(v, list) else str(v)
        hit = any(str(x).casefold() in hay.casefold() for x in (val if isinstance(val, list) else [val]))
        return hit if op == "contains" else not hit
    raise ValueError("unknown op %r" % op)


def run(rules, rows, now):
    key, label = rules.get("key", "id"), rules.get("label", "name")
    flags = rules.get("flags", [])
    group_by = rules.get("group_by")
    out_rows, totals = [], {f["id"]: {"label": f["label"], "severity": f.get("severity", "medium"), "flagged": 0, "unknown": 0, "clear": 0} for f in flags}
    groups = {}
    for r in rows:
        hit, unk = [], []
        for f in flags:
            res = test(r, f["when"], now)
            t = totals[f["id"]]
            if res is UNKNOWN:
                t["unknown"] += 1
                unk.append(f["id"])
            elif res:
                t["flagged"] += 1
                hit.append(f["id"])
            else:
                t["clear"] += 1
        score = sum(WEIGHT.get(totals[h]["severity"], 1) for h in hit)
        rec = {"key": get(r, key), "label": get(r, label), "flags": hit, "unknown": unk, "flag_score": score}
        if group_by:
            g = get(r, group_by)
            rec["group"] = g if g is not None else "(not known)"
            gr = groups.setdefault(rec["group"], {"rows": 0, "flagged_rows": 0, "flag_score": 0})
            gr["rows"] += 1
            gr["flagged_rows"] += 1 if hit else 0
            gr["flag_score"] += score
        for extra in rules.get("carry", []):
            rec[extra] = get(r, extra)
        out_rows.append(rec)
    flagged = [x for x in out_rows if x["flags"]]
    for spec in reversed(rules.get("rank", [{"field": "flag_score", "dir": "desc"}])):
        f, rev = spec["field"], spec.get("dir", "desc") == "desc"
        present = [x for x in flagged if x.get(f) is not None]
        missing = [x for x in flagged if x.get(f) is None]
        present.sort(key=lambda x: x[f].casefold() if isinstance(x[f], str) else x[f], reverse=rev)
        flagged = present + missing  # rows without the rank field always go last
    top = rules.get("top", 25)
    out = {
        "entity": rules.get("entity", "row"),
        "rows_read": len(rows),
        "rows_flagged": len(flagged),
        "rows_clean": sum(1 for x in out_rows if not x["flags"] and not x["unknown"]),
        "rows_with_unknowns": sum(1 for x in out_rows if x["unknown"]),
        "flags": totals,
        "groups": dict(sorted(groups.items(), key=lambda kv: (-kv[1]["flag_score"], str(kv[0])))) if group_by else None,
        "top": flagged[:top],
        "top_cut": max(0, len(flagged) - top),
        "now": now.isoformat(),
    }
    if rules.get("sum"):
        f = rules["sum"]
        flagged_keys = {x["key"] for x in flagged}
        vals = [(get(r, key), get(r, f)) for r in rows]
        out["sum"] = {"field": f, "all": round(sum(v or 0 for _, v in vals), 2), "flagged": round(sum(v or 0 for k, v in vals if k in flagged_keys), 2),
                      "unknown": sum(v is None for _, v in vals)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rules", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--now")
    ap.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    a = ap.parse_args(argv)
    raw = json.load(open(a.rules))
    params = dict(raw.pop("defaults", {}))  # the Skill's documented parameter defaults
    for item in a.set:
        k, _, v = item.partition("=")
        params[k.strip()] = convert(v.strip())
    rules = fill(raw, params)
    data = json.load(open(a.data))
    rows = data["rows"] if isinstance(data, dict) and "rows" in data else data
    if not isinstance(rows, list):
        sys.exit("data must be a list of rows or {\"rows\": [...]}")
    now = parse_time(a.now) if a.now else datetime.now(timezone.utc)
    json.dump(run(rules, rows, now), sys.stdout, indent=1, default=str)
    print()


if __name__ == "__main__":
    main()
