#!/usr/bin/env python3
"""Alert-to-PSA Delivery Health: did each alert reach the PSA, and are webhooks failing?

Input (stdin or a path): JSON
  params      {review_priorities: ["Critical", "High"], top_sites: 20}
  scope       text, echoed
  pages       {"read": n, "complete": bool}  complete = the last page had no nextCursor
  alerts      raw list_alerts rows (open, and optionally resolved): alertUid, priority, resolved, timestamp (ms),
              ticketNumber, source {device_name, site_uid, site_name}, actions [...], monitor_type
  sites       optional {site_uid: name} from list_sites. Alert site_name is the name when the alert was raised and
              is not updated when a site is renamed, so the current name is used when given
Output: JSON {coverage, delivery, webhooks, sites, monitor_types_without_ticket, review, verdict}

`actions` lists what Datto RMM did for the alert: TICKET_PENDING, TICKET_CREATED, TICKET_CREATION_ERROR,
TICKET_CLOSED_CALL, WEBHOOK_EXECUTED, WEBHOOK_EXECUTION_ERROR, EMAIL_SENT, COMPONENT. One entry per attempt.
"""
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

RANK = {"Critical": 0, "High": 1, "Moderate": 2, "Low": 3, "Information": 4}


def iso(ms):
    return None if ms is None else datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ticket_state(a, acts):
    if a.get("ticketNumber"):
        return "ticketed"
    if "TICKET_CREATION_ERROR" in acts:
        return "ticket_failed"
    if "TICKET_PENDING" in acts:
        return "ticket_pending"
    return "no_ticket_rule"  # no ticket action at all: the alert's monitor has no PSA ticket response


def webhook_state(acts):
    ok, bad = acts.count("WEBHOOK_EXECUTED"), acts.count("WEBHOOK_EXECUTION_ERROR")
    return "none" if not ok + bad else "all_failed" if not ok else "some_failed" if bad else "ok"


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {"review_priorities": ["Critical", "High"], "top_sites": 20, **raw.get("params", {})}
    pages, alerts, names = raw.get("pages") or {}, raw.get("alerts") or [], raw.get("sites") or {}
    delivery, webhooks, by_status = Counter(), Counter(), Counter()
    sites = defaultdict(Counter)
    no_ticket_monitors, review, seen = Counter(), [], set()
    for a in alerts:
        if a.get("alertUid") in seen:
            continue  # pages can overlap
        seen.add(a.get("alertUid"))
        acts = a.get("actions") or []
        t, w = ticket_state(a, acts), webhook_state(acts)
        status = "resolved" if a.get("resolved") else "open"
        by_status[status] += 1
        delivery[t] += 1
        webhooks[w] += 1
        src = a.get("source") or {}
        site = names.get(src.get("site_uid")) or src.get("site_name") or "unknown"
        s = sites[site]
        s["alerts"] += 1
        s[t] += 1
        s["webhook_" + w] += 1
        if t != "ticketed":
            no_ticket_monitors[a.get("monitor_type") or "unknown"] += 1
        if status == "open" and t != "ticketed" and a.get("priority") in p["review_priorities"]:
            review.append({"alert_uid": a.get("alertUid"), "priority": a.get("priority"), "raised": iso(a.get("timestamp")),
                           "hostname": src.get("device_name"), "site": site, "monitor_type": a.get("monitor_type"),
                           "ticket": t, "webhook": w, "_ts": a.get("timestamp") or 0})
    review.sort(key=lambda r: (RANK.get(r["priority"], 9), r["_ts"]))
    for r in review:
        del r["_ts"]
    n, failing = len(seen), webhooks["all_failed"] + webhooks["some_failed"]
    if not n:
        verdict = {"code": "no_alerts", "text": "No alerts read."}
    elif review or delivery["ticket_failed"] or failing:
        bits = []
        if review:
            bits.append("%d open %s alert%s with no ticket" % (len(review), "/".join(p["review_priorities"]), "s" * (len(review) != 1)))
        if delivery["ticket_failed"]:
            bits.append("%d ticket creation error%s" % (delivery["ticket_failed"], "s" * (delivery["ticket_failed"] != 1)))
        if failing:
            bits.append("webhook errors on %d of %d alerts" % (failing, n))
        verdict = {"code": "flagged", "text": "; ".join(bits) + "."}
    else:
        verdict = {"code": "clear", "text": "%d alerts read; every alert with a ticket rule has a ticket and no webhook failed." % n}
    out = {
        "coverage": {"alerts_read": n, "duplicates_skipped": len(alerts) - n, "by_status": dict(by_status),
                     "pages_read": pages.get("read"), "complete": bool(pages.get("complete")),
                     "scope": raw.get("scope"), "params": p},
        "delivery": {k: delivery[k] for k in ("ticketed", "ticket_pending", "ticket_failed", "no_ticket_rule")},
        "webhooks": {k: webhooks[k] for k in ("ok", "some_failed", "all_failed", "none")},
        "sites": sorted(({"site": k, "alerts": c["alerts"], "ticketed": c["ticketed"], "ticket_failed": c["ticket_failed"],
                          "ticket_pending": c["ticket_pending"], "no_ticket_rule": c["no_ticket_rule"],
                          "webhook_failed": c["webhook_all_failed"] + c["webhook_some_failed"], "webhook_ok": c["webhook_ok"]}
                         for k, c in sites.items()), key=lambda x: (-(x["ticket_failed"] + x["webhook_failed"]), -x["alerts"], x["site"]))[:p["top_sites"]],
        "sites_with_alerts": len(sites),
        "monitor_types_without_ticket": dict(no_ticket_monitors.most_common()),
        "review": review,
        "verdict": verdict,
    }
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
