#!/usr/bin/env python3
"""Site-to-Autotask Mapping Check: which Datto RMM sites have no Autotask company, share one, or look like duplicates?

Input (stdin or a path): JSON
  params     {similar: 0.85}  name similarity (0-1) at or above which two sites are listed as possible duplicates
  pages      {"read": n, "complete": bool}
  sites      raw list_sites rows: uid, name, onDemand, autotaskCompanyId (string, "0", or null), description, devices {total, online}
  companies  optional {site_uid: autotaskCompanyName} from get_site _enhanced
Output: JSON {coverage, unmapped, own_company, shared_company, similar_names, name_differs, on_demand, verdict}

autotaskCompanyId "0" is the Autotask owner company (the MSP itself): reported, not counted as unmapped.
"""
import json
import sys
from collections import defaultdict
from difflib import SequenceMatcher
from itertools import combinations


def norm(s):
    return " ".join((s or "").lower().split())


def cid(s):
    return str(s.get("autotaskCompanyId") or "").strip()


def row(s):
    d = s.get("devices") or {}
    return {"site": (s.get("name") or "").strip(), "uid": s.get("uid"), "company_id": s.get("autotaskCompanyId"),
            "devices": d.get("total", 0), "online": d.get("online", 0)}


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    raw = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    p = {"similar": 0.85, **raw.get("params", {})}
    pages, companies = raw.get("pages") or {}, raw.get("companies") or {}
    sites = [s for s in raw.get("sites") or [] if not s.get("onDemand")]
    on_demand = [row(s) for s in raw.get("sites") or [] if s.get("onDemand")]
    by_devices = lambda rows: sorted(rows, key=lambda r: (-r["devices"], r["site"]))
    unmapped = by_devices([row(s) for s in sites if not cid(s)])
    own = by_devices([row(s) for s in sites if cid(s) == "0"])
    groups = defaultdict(list)
    for s in sites:
        if cid(s) not in ("", "0"):
            groups[cid(s)].append(row(s))
    shared = [{"company_id": c, "sites": by_devices(rs)} for c, rs in sorted(groups.items()) if len(rs) > 1]
    # ponytail: O(n^2) pairwise compare, fine for hundreds of sites
    similar = sorted(({"a": row(a), "b": row(b), "score": round(r, 2)} for a, b in combinations(sites, 2)
                      if (r := SequenceMatcher(None, norm(a.get("name")), norm(b.get("name"))).ratio()) >= p["similar"]),
                     key=lambda x: -x["score"])
    differs = [{**row(s), "company_name": companies[s["uid"]]} for s in sites
               if s.get("uid") in companies and companies[s["uid"]] and norm(companies[s["uid"]]) != norm(s.get("name"))]
    n = len(unmapped) + len(shared) + len(similar) + len(differs)
    if not sites:
        verdict = {"code": "no_sites", "text": "No sites read."}
    elif n:
        bits = [t % k for t, k in (("%d site(s) with no Autotask company", len(unmapped)), ("%d company id(s) on more than one site", len(shared)),
                                    ("%d pair(s) of similar site names", len(similar)), ("%d site name(s) differ from the company name", len(differs))) if k]
        verdict = {"code": "flagged", "text": "; ".join(bits) + "."}
    else:
        verdict = {"code": "clear", "text": "All %d sites map to their own Autotask company." % len(sites)}
    out = {
        "coverage": {"sites_read": len(sites) + len(on_demand), "on_demand": len(on_demand), "company_names_read": len(companies),
                     "pages_read": pages.get("read"), "complete": bool(pages.get("complete")), "params": p},
        "unmapped": unmapped, "unmapped_devices": sum(r["devices"] for r in unmapped),
        "own_company": own, "shared_company": shared, "similar_names": similar, "name_differs": differs,
        "on_demand": on_demand, "verdict": verdict,
    }
    json.dump(out, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
