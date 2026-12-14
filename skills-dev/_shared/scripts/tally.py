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
older_than_days, newer_than_days, version_lt, version_gte, all (list of conditions), any (list of conditions),
any_not_in (the row's list has an item that is not in the value list; the row output lists those items
under `not_allowed.<flag id>`), in_field (the row's value is in the list held by the row field named in `value`).
Both compare account names: case is ignored, and a DOMAIN\\ or PC\\ prefix is ignored unless both sides have one.
len_gt (the row's list has more items than `value`).

Optional `extra_groups`: a list of {"name", "by" (field or list of fields), "min_rows", "cap", "driver" (field),
"of" (field), "of_cap", "carry" (fields), "where" (a condition rows must pass)}. Each gives rows per group, `at_or_over`
min_rows (null when capped below min_rows), `at_cap`, the most common `driver` value, and, with `of`, how many distinct
`of` values there are, how many of them reach min_rows (`distinct_at_or_over`) and how many are at `of_cap` below
min_rows (`distinct_unknown`). Rows missing a `by` field, or whose `where` cannot be decided (for example no
timestamp), are counted in `unknown_rows`. Output: `extra_groups.<name>`.

Rows with the same key are counted once; the last one read wins (an alert read open, then resolved, is resolved).
`rows_deduped` says how many rows were dropped.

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
from collections import Counter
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


def same_account(a, b):
    a, b = str(a).casefold(), str(b).casefold()
    if "\\" in a and "\\" in b:
        return a == b
    return a.rsplit("\\", 1)[-1] == b.rsplit("\\", 1)[-1]


def not_allowed(v, allowed):
    items = v if isinstance(v, list) else [v]
    allowed = allowed if isinstance(allowed, list) else [allowed]
    return [x for x in items if not any(same_account(x, a) for a in allowed)]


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
    if op == "any_not_in":
        return bool(not_allowed(v, val))
    if op == "in_field":
        pool = get(row, val)
        if pool is None:
            return UNKNOWN
        pool = pool if isinstance(pool, list) else [pool]
        return any(same_account(v, x) for x in pool)
    if op == "len_gt":
        if not isinstance(v, list):
            return UNKNOWN
        try:
            return len(v) > float(val)
        except (TypeError, ValueError):
            return UNKNOWN
    if op in ("contains", "not_contains"):
        hay = " ".join(map(str, v)) if isinstance(v, list) else str(v)
        hit = any(str(x).casefold() in hay.casefold() for x in (val if isinstance(val, list) else [val]))
        return hit if op == "contains" else not hit
    raise ValueError("unknown op %r" % op)


def dedupe(rows, key):
    """Keep one row per key, in first-seen order, holding the last row read."""
    at, out = {}, []
    for r in rows:
        k = get(r, key)
        k = json.dumps(k, sort_keys=True) if isinstance(k, (list, dict)) else k
        if k in at:
            out[at[k]] = r
            continue
        if k is not None:
            at[k] = len(out)
        out.append(r)
    return out


def run(rules, rows, now):
    key, label = rules.get("key", "id"), rules.get("label", "name")
    read = len(rows)
    rows = dedupe(rows, key)
    flags = rules.get("flags", [])
    group_by = rules.get("group_by")
    out_rows, totals = [], {f["id"]: {"label": f["label"], "severity": f.get("severity", "medium"), "flagged": 0, "unknown": 0, "clear": 0} for f in flags}
    groups = {}
    for r in rows:
        hit, unk, extra = [], [], {}
        for f in flags:
            res = test(r, f["when"], now)
            t = totals[f["id"]]
            if res is UNKNOWN:
                t["unknown"] += 1
                unk.append(f["id"])
            elif res:
                t["flagged"] += 1
                hit.append(f["id"])
                if f["when"].get("op") == "any_not_in":
                    extra.setdefault(f["id"], not_allowed(get(r, f["when"]["field"]), f["when"].get("value")))
            else:
                t["clear"] += 1
        score = sum(WEIGHT.get(totals[h]["severity"], 1) for h in hit)
        rec = {"key": get(r, key), "label": get(r, label), "flags": hit, "unknown": unk, "flag_score": score}
        if extra:
            rec["not_allowed"] = extra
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
        "rows_deduped": read - len(rows),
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
    if rules.get("extra_groups"):
        out["extra_groups"] = extra_groups(rules, rows, now)
    return out


def extra_groups(rules, rows, now):
    out = {}
    top = rules.get("top", 25)
    for s in rules.get("extra_groups", []):
        by = s["by"] if isinstance(s["by"], list) else [s["by"]]
        floor, cap = s.get("min_rows"), s.get("cap")
        groups, unknown_rows = {}, 0
        for r in rows:
            if "where" in s:
                res = test(r, s["where"], now)
                if res is UNKNOWN:
                    unknown_rows += 1
                if res is not True:
                    continue
            parts = [get(r, f) for f in by]
            if any(p is None for p in parts):
                unknown_rows += 1
                continue
            key = " | ".join(str(p) for p in parts)
            g = groups.setdefault(key, {"rows": 0, "driver": Counter(), "of": Counter(), "carry": {}})
            g["rows"] += 1
            for src in ("driver", "of"):
                if s.get(src) and get(r, s[src]) is not None:
                    g[src][str(get(r, s[src]))] += 1
            for c in s.get("carry", []):
                g["carry"].setdefault(c, get(r, c))
        listed = []
        for key, g in groups.items():
            rec = {"group": key, "rows": g["rows"]}
            at_cap = cap is not None and g["rows"] >= cap
            if floor is not None:
                if g["rows"] >= floor:
                    rec["at_or_over"] = True
                elif at_cap:
                    rec["at_or_over"] = None
                else:
                    rec["at_or_over"] = False
            if cap is not None:
                rec["at_cap"] = at_cap
            if g["driver"]:
                name, n = sorted(g["driver"].items(), key=lambda kv: (-kv[1], kv[0]))[0]
                rec["driver"] = {"value": name, "rows": n}
            if g["of"]:
                rec["distinct"] = len(g["of"])
                if floor is not None:
                    rec["distinct_at_or_over"] = sum(1 for c in g["of"].values() if c >= floor)
                    of_cap = s.get("of_cap")
                    if of_cap is not None:
                        rec["distinct_unknown"] = sum(1 for c in g["of"].values() if of_cap <= c < floor)
            rec.update(g["carry"])
            listed.append(rec)
        listed.sort(key=lambda x: (-x["rows"], x["group"]))
        out[s["name"]] = {"groups_total": len(listed),
                          "groups_at_or_over": sum(1 for x in listed if x.get("at_or_over") is True),
                          "groups_unknown": sum(1 for x in listed if "at_or_over" in x and x["at_or_over"] is None),
                          "unknown_rows": unknown_rows,
                          "groups_cut": max(0, len(listed) - top), "groups": listed[:top]}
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
    if now is None:
        sys.exit("--now must be an ISO time such as 2026-12-14T09:00:00-05:00, got %r" % a.now)
    json.dump(run(rules, rows, now), sys.stdout, indent=1, default=str)
    print()


if __name__ == "__main__":
    main()
