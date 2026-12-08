#!/usr/bin/env python3
"""Offline proof for Autotask / IT Glue / trifecta Q4 skills.

No live connector calls. Runs bundled scripts on sample rows and
checks SKILL.md for tools that are not on the configured Datto RMM
connector (Autotask/IT Glue tools are expected and recorded as
'not run: connector not set up').
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path("/home/ubuntu/kaseya/skill-tests/q4-2026-12-01")
OFFLINE = ROOT / "offline"
OUT = ROOT / "offline-results"
OUT.mkdir(exist_ok=True)

DATTO_TOOLS = {
    "get_alert", "get_device", "get_device_audit", "get_job_status", "get_site",
    "list_activity_logs", "list_alerts", "list_components", "list_device_filters",
    "list_device_software", "list_devices", "list_patches", "list_sites",
    "create_job", "resolve_alert", "update_device_udfs",
}
# Common Autotask / IT Glue tool names we expect to see (not configured)
EXPECTED_OTHER = {
    "query_entity", "get_ticket", "describe_entity", "search_tickets",
    "create_ticket_note", "update_ticket",
}

TOOL_RE = re.compile(r"`([a-z][a-z0-9_]{2,})`")


def extract_tools(skill_md: str) -> list[str]:
    # Prefer the Tools table if present
    names = []
    seen = set()
    for m in TOOL_RE.findall(skill_md):
        # filter prose words
        if m in {
            "python", "and", "the", "for", "with", "from", "that", "this",
            "default", "alpha", "markdown", "coverage", "verdict", "params",
        }:
            continue
        if m.startswith(("list_", "get_", "create_", "update_", "resolve_", "query_", "search_", "describe_")) or m in EXPECTED_OTHER or m.endswith("_entity") or m.startswith("itglue") or "ticket" in m or "config" in m:
            if m not in seen:
                seen.add(m)
                names.append(m)
    return names


def run_script(script: Path, payload: dict, label: str) -> dict:
    data = json.dumps(payload)
    proc = subprocess.run(
        ["python3", "-I", str(script)],
        input=data,
        text=True,
        capture_output=True,
        cwd=str(script.parent.parent),
        timeout=30,
    )
    result = {
        "label": label,
        "script": script.name,
        "exit": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }
    if proc.returncode == 0:
        try:
            result["json"] = json.loads(proc.stdout)
        except Exception as e:
            result["json_error"] = str(e)
    return result


# ---------- samples (built from each script's documented schema; invented, not live) ----------

NOW = "2026-12-01T16:20:00Z"

dup_payload = {
    "params": {"window_days": 30, "repeat_threshold": 3, "similarity": 0.5, "dup_window_days": 7, "open_threshold": 3},
    "now": NOW,
    "cap": None,
    "tickets": [
        {"number": "T1", "title": "Printer not working in finance", "company": "Northwind", "contact": "Alice", "ci": "NWL-PRN01", "status": "New", "is_open": True, "created": "2026-11-05T10:00:00Z", "owner": "Pat", "note_count": 2},
        {"number": "T2", "title": "Printer is not working finance", "company": "Northwind", "contact": "Alice", "ci": "NWL-PRN01", "status": "In Progress", "is_open": True, "created": "2026-11-12T10:00:00Z", "owner": "Pat", "note_count": 4},
        {"number": "T3", "title": "Printer down again", "company": "Northwind", "contact": "Alice", "ci": "NWL-PRN01", "status": "New", "is_open": True, "created": "2026-11-20T10:00:00Z", "owner": None, "note_count": 1},
        {"number": "T4", "title": "VPN cannot connect", "company": "Northwind", "contact": "Bob", "ci": "NWL-WS07", "status": "New", "is_open": True, "created": "2026-11-21T10:00:00Z", "owner": "Pat", "note_count": 0},
        {"number": "T5", "title": "VPN cannot connect", "company": "Contoso", "contact": "Cara", "ci": "CON-WS01", "status": "New", "is_open": True, "created": "2026-11-22T10:00:00Z", "owner": "Sam", "note_count": 0},
    ],
}
# empty
dup_empty = {"params": {}, "now": NOW, "tickets": [], "cap": None}

stale_payload = {
    "params": {"quiet_days": 3, "waiting_days": 2, "waiting_customer_words": ["waiting on customer", "waiting customer"], "waiting_vendor_words": ["waiting on vendor", "waiting vendor"]},
    "now": NOW,
    "priorities": ["Critical", "High", "Medium", "Low"],
    "cap": None,
    "tickets": [
        {"number": "T10", "title": "Server down", "company": "Northwind", "status": "In Progress", "priority": "High", "owner": "Pat", "created": "2026-11-01T10:00:00Z", "last_activity": "2026-11-20T10:00:00Z", "due": "2026-11-25T10:00:00Z", "is_complete": False, "last_note_who": "technician", "last_note": "Still looking"},
        {"number": "T11", "title": "Waiting on quote", "company": "Northwind", "status": "Waiting on Customer", "priority": "Medium", "owner": "Pat", "created": "2026-11-10T10:00:00Z", "last_activity": "2026-11-15T10:00:00Z", "due": None, "is_complete": False, "last_note_who": "customer", "last_note": "Will send PO"},
        {"number": "T12", "title": "Unassigned laptop", "company": "Contoso", "status": "New", "priority": "Critical", "owner": None, "created": "2026-11-28T10:00:00Z", "last_activity": "2026-11-28T10:00:00Z", "due": None, "is_complete": False, "last_note_who": "system", "last_note": "Created"},
    ],
}
stale_empty = {"params": {}, "now": NOW, "priorities": ["Critical", "High", "Medium", "Low"], "tickets": [], "cap": None}

# triage - inspect script after
# config hygiene, doc league, close_out - inspect

def main():
    report = {"started": datetime.now(ZoneInfo("America/New_York")).isoformat(), "skills": []}

    # We fill scripts after reading remaining headers if needed; first dump tool lists and try known scripts
    skill_scripts = {
        "autotask-repeat-contact-and-duplicate-ticket-finder": ("scripts/dup_find.py", [dup_payload, dup_empty], ["sample repeats/duplicates", "empty tickets"]),
        "autotask-stale-and-waiting-ticket-sweep": ("scripts/stale_rank.py", [stale_payload, stale_empty], ["sample stale/waiting", "empty tickets"]),
    }

    # Load remaining payload builders after inspecting scripts live
    extra = inspect_and_build()
    skill_scripts.update(extra)

    for skill, (rel, payloads, labels) in skill_scripts.items():
        d = OFFLINE / skill
        skill_md = (d / "SKILL.md").read_text(encoding="utf-8")
        tools = extract_tools(skill_md)
        datto = [t for t in tools if t in DATTO_TOOLS]
        unknown_to_datto = [t for t in tools if t not in DATTO_TOOLS]
        entry = {
            "skill": skill,
            "live": "not run: connector not set up",
            "tools_mentioned": tools,
            "tools_on_datto_connector": datto,
            "tools_not_on_datto_connector": unknown_to_datto,
            "script_runs": [],
        }
        script = d / rel
        if script.exists():
            for payload, label in zip(payloads, labels):
                try:
                    r = run_script(script, payload, label)
                except Exception as e:
                    r = {"label": label, "script": script.name, "exit": "exception", "error": str(e)}
                entry["script_runs"].append({k: v for k, v in r.items() if k != "json" or True})
        else:
            entry["script_missing"] = rel
        report["skills"].append(entry)
        # write per-skill json
        (OUT / f"{skill}.json").write_text(json.dumps(entry, indent=2, default=str) + "\n", encoding="utf-8")
        print("===", skill, "tools", tools, "runs", [(r.get("label"), r.get("exit")) for r in entry["script_runs"]])

    report["ended"] = datetime.now(ZoneInfo("America/New_York")).isoformat()
    (OUT / "offline-summary.json").write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    print("wrote", OUT / "offline-summary.json")


def inspect_and_build():
    """Read remaining scripts and build sample payloads from their expected keys."""
    out = {}

    # triage
    triage = (OFFLINE / "autotask-ticket-triage-and-routing" / "scripts" / "triage_rank.py").read_text()
    # We'll use a conservative payload matching typical sibling scripts
    # Inspect by running with a crafted payload after we print docstring
    (OUT / "_triage_head.txt").write_text("\n".join(triage.splitlines()[:80]), encoding="utf-8")

    hyg = (OFFLINE / "itglue-configuration-hygiene" / "scripts" / "config_hygiene.py").read_text()
    (OUT / "_hygiene_head.txt").write_text("\n".join(hyg.splitlines()[:80]), encoding="utf-8")

    league = (OFFLINE / "itglue-documentation-coverage-league" / "scripts" / "doc_league.py").read_text()
    (OUT / "_league_head.txt").write_text("\n".join(league.splitlines()[:80]), encoding="utf-8")

    close = (OFFLINE / "trifecta-close-out-sweep" / "scripts" / "close_out.py").read_text()
    (OUT / "_close_head.txt").write_text("\n".join(close.splitlines()[:80]), encoding="utf-8")

    # stale already handled; we still need to fill triage/hygiene/league/close after first inspect
    # This function is called before the loop, so we must return payloads now.
    # Parse quickly from the heads we already saw / will infer.

    # triage_rank: typically tickets + picklists
    triage_payload = {
        "params": {},
        "now": NOW,
        "picklists": {
            "queue": ["Service Desk", "Infrastructure"],
            "issue_type": ["Hardware", "Software"],
            "sub_issue_type": ["Printer", "VPN"],
            "priority": ["Critical", "High", "Medium", "Low"],
        },
        "ticket": {
            "number": "T200",
            "title": "Printer not working",
            "description": "Finance printer is offline",
            "company": "Northwind",
            "queue": None,
            "issue_type": None,
            "sub_issue_type": None,
            "priority": None,
            "owner": None,
            "device": "NWL-PRN01",
            "status": "New",
        },
        "history": [
            {"number": "T1", "title": "Printer not working in finance", "company": "Northwind", "queue": "Service Desk", "issue_type": "Hardware", "sub_issue_type": "Printer", "priority": "Medium", "owner": "Pat", "status": "Complete", "device": "NWL-PRN01"},
            {"number": "T2", "title": "Printer jam", "company": "Northwind", "queue": "Service Desk", "issue_type": "Hardware", "sub_issue_type": "Printer", "priority": "Low", "owner": "Pat", "status": "Complete", "device": "NWL-PRN01"},
            {"number": "T3", "title": "VPN cannot connect", "company": "Northwind", "queue": "Infrastructure", "issue_type": "Software", "sub_issue_type": "VPN", "priority": "High", "owner": "Sam", "status": "Complete", "device": "NWL-WS07"},
        ],
    }
    triage_empty = {"params": {}, "now": NOW, "picklists": {"queue": ["Service Desk"], "issue_type": ["Hardware"], "sub_issue_type": ["Printer"], "priority": ["High"]}, "ticket": {"number": "T201", "title": "Unknown issue", "description": "", "company": "NewCo", "queue": None, "issue_type": None, "sub_issue_type": None, "priority": None, "owner": None, "device": None, "status": "New"}, "history": []}

    # We'll adjust if first run fails; also try if script uses different keys by falling back later
    out["autotask-ticket-triage-and-routing"] = ("scripts/triage_rank.py", [triage_payload, triage_empty], ["history match", "no history"])

    # IT Glue config hygiene
    hyg_payload = {
        "params": {},
        "now": NOW,
        "configurations": [
            {"id": 1, "name": "NWL-SRV01", "organization": "Northwind", "type": "Server", "status": "Active", "primary_ip": None, "mac": None, "serial": "ABC", "updated": "2025-01-01T00:00:00Z"},
            {"id": 2, "name": "NWL-SRV01", "organization": "Northwind", "type": "Server", "status": "Active", "primary_ip": "10.0.0.5", "mac": "00:11:22:33:44:55", "serial": "ABC", "updated": "2026-11-01T00:00:00Z"},
            {"id": 3, "name": "OldPC", "organization": "Northwind", "type": "Workstation", "status": "Active", "primary_ip": "10.0.0.9", "mac": "00:11:22:33:44:66", "serial": "XYZ", "updated": "2024-01-01T00:00:00Z"},
        ],
    }
    hyg_empty = {"params": {}, "now": NOW, "configurations": []}
    out["itglue-configuration-hygiene"] = ("scripts/config_hygiene.py", [hyg_payload, hyg_empty], ["sample configs", "empty configs"])

    league_payload = {
        "params": {},
        "now": NOW,
        "organizations": [
            {"id": 1, "name": "Northwind", "configs": 10, "flexible_assets": 2, "documents": 1, "passwords": 0, "contacts": 3, "locations": 1},
            {"id": 2, "name": "Contoso", "configs": 20, "flexible_assets": 20, "documents": 20, "passwords": 20, "contacts": 20, "locations": 5},
        ],
    }
    league_empty = {"params": {}, "now": NOW, "organizations": []}
    out["itglue-documentation-coverage-league"] = ("scripts/doc_league.py", [league_payload, league_empty], ["sample orgs", "empty orgs"])

    close_payload = {
        "params": {"batch_cap": 20, "read_at": "2026-12-01 16:20 UTC"},
        "items": [
            {"alert_uid": "a1", "hostname": "NWL-SRV02", "site": "Northwind", "monitor_type": "offline", "device_online": True, "ticket_id": 100, "ticket_open": True},
            {"alert_uid": "a2", "hostname": "NWL-SRV03", "site": "Northwind", "monitor_type": "patch", "patch_installed": True, "ticket_id": None, "ticket_open": False},
            {"alert_uid": "a3", "hostname": "NWL-SRV04", "site": "Northwind", "monitor_type": "offline", "device_online": False, "ticket_id": 101, "ticket_open": True},
        ],
    }
    close_empty = {"params": {"batch_cap": 20, "read_at": "2026-12-01 16:20 UTC"}, "items": []}
    out["trifecta-close-out-sweep"] = ("scripts/close_out.py", [close_payload, close_empty], ["sample alerts with/without proof", "empty items"])
    return out


if __name__ == "__main__":
    main()
