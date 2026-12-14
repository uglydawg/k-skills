#!/usr/bin/env python3
"""Margin per recurring service line from raw Autotask rows (very early alpha, 13 Dec 2026).

    python3 scripts/service_margin.py < raw.json

Input, rows exactly as `query_entity` returned them:
    {"params": {}, "contracts": [...], "contract_services": [...], "units": [...], "services": [...]}
`units` are the ContractServiceUnits rows whose period covers today. Their price and cost are totals for the
billing period, so a quarterly line is divided by its months before anything is added up.
Params: margin_floor (20), top (25).
"""
import json
import sys
from collections import defaultdict
from datetime import date

KINDS = ["below_cost", "at_cost", "under_floor"]


def rid(v):
    return v.get("id", v.get("value")) if isinstance(v, dict) else v


def label(v):
    return (v.get("label") or v.get("name")) if isinstance(v, dict) else v


def months(u):
    a, b = (date.fromisoformat(u[k][:10]) for k in ("startDate", "endDate"))
    return max(1, round(((b - a).days + 1) / 30.4))


def kind_of(margin, pct, floor):
    if margin < 0:
        return "below_cost"
    if margin == 0:
        return "at_cost"
    return "under_floor" if pct < floor else "ok"


def verdict(lines, flagged, no_cost):
    if not lines:
        return ("cost_not_recorded", "🟠") if no_cost else ("no_lines", None)
    if any(x["kind"] == "below_cost" for x in flagged):
        return "below_cost", "🔴"
    if flagged:
        return "thin", "🟠"
    return ("clear_but_costs_missing", "🟠") if no_cost else ("clear", "🟢")


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(sys.stdin)
    p = dict({"margin_floor": 20, "top": 25}, **raw.get("params", {}))
    contracts = {c["id"]: c for c in raw["contracts"]}
    active = {i: c for i, c in contracts.items() if label(c.get("status")) == "Active"}
    services = {s["id"]: s.get("name") for s in raw.get("services", [])}
    units = defaultdict(list)
    for u in raw["units"]:
        units[rid(u["contractServiceID"])].append(u)

    lines, no_cost, no_period, outside, companies = [], [], 0, 0, defaultdict(lambda: [0, 0.0, 0.0])
    for s in raw["contract_services"]:
        c = active.get(rid(s["contractID"]))
        if not c:
            outside += 1
            continue
        if not units[s["id"]]:
            no_period += 1
            continue
        price = sum((u.get("price") or 0) / months(u) for u in units[s["id"]])
        cost = sum((u.get("cost") or 0) / months(u) for u in units[s["id"]])
        row = {"line_id": s["id"], "company": label(c.get("companyID")), "contract": c.get("contractName"),
               "service": services.get(rid(s["serviceID"])) or s.get("invoiceDescription") or s.get("internalDescription") or "Service %s" % rid(s["serviceID"]),
               "units": sum(u.get("units") or 0 for u in units[s["id"]]), "price_month": round(price, 2)}
        if not cost:  # Autotask stores an unfilled cost as 0, so 0 is not a 100 % margin
            no_cost.append(row)
            continue
        margin = round(price - cost, 2)
        pct = round(100 * (price - cost) / price, 1) if price else None
        kind = kind_of(margin, pct, p["margin_floor"])
        lines.append(dict(row, cost_month=round(cost, 2), margin_month=margin, margin_pct=pct, kind=kind))
        t = companies[row["company"]]
        t[0] += kind != "ok"
        t[1] += price
        t[2] += cost
    flagged = sorted((x for x in lines if x["kind"] != "ok"), key=lambda x: (KINDS.index(x["kind"]), x["margin_month"] if x["kind"] == "below_cost" else -x["price_month"], x["service"]))
    counts = {k: sum(x["kind"] == k for x in lines) for k in KINDS + ["ok"]}
    no_cost.sort(key=lambda x: -x["price_month"])
    code, color = verdict(lines, flagged, no_cost)
    json.dump({"verdict": {"code": code, "color": color},
               "contracts": {"active": len(active), "not_active": len(contracts) - len(active)},
               "lines": dict(counts, with_cost=len(lines), cost_not_recorded=len(no_cost), no_cost_and_no_price=sum(not x["price_month"] for x in no_cost), no_current_period=no_period, outside_scope_or_inactive=outside),
               "loss_month": round(-sum(x["margin_month"] for x in lines if x["kind"] == "below_cost"), 2),
               "price_month_without_cost": round(sum(x["price_month"] for x in no_cost), 2),
               "rows": flagged[:p["top"]], "rows_cut": max(0, len(flagged) - p["top"]),
               "cost_not_recorded": no_cost[:p["top"]], "cost_not_recorded_cut": max(0, len(no_cost) - p["top"]),
               "companies_cut": max(0, len(companies) - p["top"]),
               "companies": [{"company": k, "flagged_lines": n, "price_month": round(a, 2), "cost_month": round(b, 2), "margin_pct": round(100 * (a - b) / a, 1) if a else None}
                             for k, (n, a, b) in sorted(companies.items(), key=lambda kv: (-kv[1][0], kv[1][1] - kv[1][2]))[:p["top"]]]},
              sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
