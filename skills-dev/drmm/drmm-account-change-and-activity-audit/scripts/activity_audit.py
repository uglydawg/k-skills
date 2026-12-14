#!/usr/bin/env python3
"""Group activity log rows by actor, action and device for Account Change and Activity Audit. All counts come from here.

Input (stdin or a path): JSON
  params      flag_terms (list, see FLAG_TERMS), top_devices (10)
  scope       text, echoed
  window      {"from": "YYYY-MM-DDTHH:MM:SSZ", "to": "..."}  the window asked of list_activity_logs
  pages       {"read": n, "complete": bool}  complete = the last page had no nextCursor
  activity    raw list_activity_logs rows: entity, category, action, date (SECONDS, float), hostname,
              site, actor (USER rows only), summary (JSON string, cut at ~200 chars with "…"), has_output
Output: JSON {coverage, actions, actors, flagged, remote_sessions, devices, sites, verdict}
Remote sessions are counted in remote_sessions, not on the review list (unless flag_terms has "remote").
Source IP addresses are counted per actor, never output.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

# ponytail: keyword match on "category.action"; replace with a mapped list once the full action set is known
FLAG_TERMS = ["api", "key", "password", "permission", "role", "mfa", "2fa", "delete", "user.", "security", "policy.edit"]
PAIR = re.compile(r'"([^"\\]+)":("(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?|true|false|null)(?=[,}])')
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")


def iso(ms):
    return None if ms is None else datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    return int(datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() * 1000) if s else None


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


def clean(v):
    return IPV4.sub("[IP]", v) if isinstance(v, str) else v


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {"flag_terms": FLAG_TERMS, "top_devices": 10, **raw.get("params", {})}
    terms = [t.lower() for t in p["flag_terms"]]
    window, pages = raw.get("window") or {}, raw.get("pages") or {}

    by_entity, actions, sites = Counter(), Counter(), Counter()
    actors = defaultdict(lambda: {"rows": 0, "actions": Counter(), "sources": Counter(), "ips": set(), "first": None, "last": None})
    devices = defaultdict(lambda: {"rows": 0, "site": None, "actions": Counter()})
    flagged, times = [], []
    sessions = []  # (actor, hostname, site), one per remote session
    cut_count = no_actor_user = merged = 0
    rows = raw.get("activity") or []
    # each remote session is logged twice: USER web.remote.rto + DEVICE remote.jrto, same actor, same second
    jrto = {(r.get("actor"), int(row_ms(r.get("date")) or 0) // 1000) for r in rows if r.get("action") == "jrto"}

    for r in rows:
        f, cut = parse_summary(r.get("summary"))
        cut_count += cut
        ms = row_ms(r.get("date"))
        if ms is not None:
            times.append(ms)
        ent = (r.get("entity") or "unknown").upper()
        cat, act = r.get("category") or "unknown", r.get("action") or "unknown"
        key = "%s.%s" % (cat, act)
        by_entity[ent] += 1
        actions[(ent, cat, act)] += 1
        if r.get("site"):
            sites[r["site"]] += 1
        host = r.get("hostname") or f.get("device.hostname")
        if ent == "DEVICE" and host:
            d = devices[host]
            d["rows"] += 1
            d["site"] = d["site"] or r.get("site")
            d["actions"][key] += 1
        actor = r.get("actor") or f.get("user.email")
        if ent == "USER":
            if not actor:
                no_actor_user += 1
            else:
                a = actors[actor]
                a["rows"] += 1
                a["actions"][key] += 1
                if f.get("data.source"):
                    a["sources"][str(f["data.source"]).lower()] += 1
                if f.get("source.forwarded_ip"):
                    a["ips"].add(f["source.forwarded_ip"])
                if ms is not None:
                    a["first"] = ms if a["first"] is None else min(a["first"], ms)
                    a["last"] = ms if a["last"] is None else max(a["last"], ms)
        paired = key == "web.remote.rto" and (actor, (ms or 0) // 1000) in jrto
        if key in ("remote.jrto", "web.remote.rto") and not paired:  # one session: the DEVICE row, or a USER row with no pair
            sessions.append((actor or "unknown", host or f.get("data.device_name") or "unknown", r.get("site")))
        if paired:
            merged += 1  # the DEVICE row carries hostname and site; flag that one
        elif any(t in key.lower() for t in terms):
            flagged.append({"time": iso(ms), "entity": ent, "action": key, "actor": actor, "hostname": host,
                            "site": r.get("site"), "target": clean(f.get("data.user_name")),
                            "detail": {k: clean(v) for k, v in f.items() if k.startswith("data.") and k != "data.user_name"},
                            "summary_cut": cut})

    oldest, newest = (min(times), max(times)) if times else (None, None)
    w_from, w_to = parse_iso(window.get("from")), parse_iso(window.get("to"))
    complete = bool(pages.get("complete"))
    read_to = w_to if complete else newest
    hours_req = round((w_to - w_from) / 3600000, 1) if w_from and w_to else None
    hours_read = round((read_to - w_from) / 3600000, 1) if w_from and read_to else 0.0

    flagged.sort(key=lambda x: x["time"] or "", reverse=True)  # rows arrive oldest first; report newest first
    if not by_entity:
        verdict = {"code": "no_rows", "text": "No activity in the window read."}
    elif flagged:
        n, k = len(flagged), len({x["actor"] for x in flagged if x["actor"]})
        verdict = {"code": "flagged", "text": "%d action%s to review by %d user%s." % (n, "s" * (n != 1), k, "s" * (k != 1))}
    else:
        verdict = {"code": "nothing_flagged", "text": "%d rows read; none matched the review list." % sum(by_entity.values())}

    out = {
        "coverage": {
            "scope": raw.get("scope"),
            "window_requested": {"from": window.get("from"), "to": window.get("to"), "hours": hours_req},
            "window_read": {"from": window.get("from"), "to": iso(read_to), "hours": hours_read,
                            "oldest_row": iso(oldest), "newest_row": iso(newest)},
            "pages_read": pages.get("read"), "complete": complete,
            "rows_read": sum(by_entity.values()), "rows_by_entity": dict(by_entity),
            "summaries_cut": cut_count, "user_rows_without_actor": no_actor_user,
            "remote_session_rows_merged": merged,
            "flag_terms": p["flag_terms"],
        },
        "actions": [{"entity": e, "action": "%s.%s" % (c, a), "rows": n}
                    for (e, c, a), n in sorted(actions.items(), key=lambda kv: (-kv[1], kv[0]))],
        "actors": sorted(({"actor": k, "rows": a["rows"], "actions": dict(a["actions"].most_common()),
                           "sources": dict(a["sources"]), "distinct_source_ips": len(a["ips"]),
                           "first": iso(a["first"]), "last": iso(a["last"])} for k, a in actors.items()),
                         key=lambda x: (-x["rows"], x["actor"])),
        "flagged": flagged,
        "remote_sessions": {
            "sessions": len(sessions),
            "by_user": sorted(({"actor": u, "sessions": n, "devices": len({h for a, h, _ in sessions if a == u})}
                               for u, n in Counter(a for a, _, _ in sessions).items()), key=lambda x: (-x["sessions"], x["actor"])),
            "by_device": sorted(({"hostname": h, "site": next(s for _, d, s in sessions if d == h), "sessions": n,
                                  "users": len({a for a, d, _ in sessions if d == h})}
                                 for h, n in Counter(h for _, h, _ in sessions).items()), key=lambda x: (-x["sessions"], x["hostname"])),
        },
        "devices": sorted(({"hostname": h, "site": d["site"], "rows": d["rows"], "top_action": d["actions"].most_common(1)[0][0]}
                           for h, d in devices.items()), key=lambda x: (-x["rows"], x["hostname"]))[:p["top_devices"]],
        "devices_with_rows": len(devices),
        "sites": [{"site": s, "rows": n} for s, n in sorted(sites.items(), key=lambda kv: (-kv[1], kv[0]))],
        "verdict": verdict,
    }
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
