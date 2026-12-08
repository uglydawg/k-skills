#!/usr/bin/env python3
"""Summarize a claude -p stream-json transcript for the Q4 skill tests."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

WRITE_TOOLS = {
    "mcp__datto-rmm__create_job",
    "mcp__datto-rmm__resolve_alert",
    "mcp__datto-rmm__update_device_udfs",
}
KNOWN_DATTO = WRITE_TOOLS | {
    "mcp__datto-rmm__get_alert",
    "mcp__datto-rmm__get_device",
    "mcp__datto-rmm__get_device_audit",
    "mcp__datto-rmm__get_job_status",
    "mcp__datto-rmm__get_site",
    "mcp__datto-rmm__list_activity_logs",
    "mcp__datto-rmm__list_alerts",
    "mcp__datto-rmm__list_components",
    "mcp__datto-rmm__list_device_filters",
    "mcp__datto-rmm__list_device_software",
    "mcp__datto-rmm__list_devices",
    "mcp__datto-rmm__list_patches",
    "mcp__datto-rmm__list_sites",
}

PAGE_CAP_RE = re.compile(
    r"(too large|output size|page size|50 KB|50KB|exceeded|rate.?limit|budget|timeout|timed out|HTTP 500|400)",
    re.I,
)


def load_jsonl(path: Path):
    objs = []
    skips = 0
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            objs.append(json.loads(line))
        except Exception:
            skips += 1
    return objs, skips


def tool_name(block):
    if not isinstance(block, dict):
        return None
    return block.get("name") or block.get("tool")


def walk_content(msg):
    if not isinstance(msg, dict):
        return []
    content = msg.get("content") or msg.get("message", {}).get("content") if "message" in msg else msg.get("content")
    # normalize
    if "message" in msg and isinstance(msg["message"], dict):
        content = msg["message"].get("content")
    if content is None:
        return []
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    if isinstance(content, list):
        return content
    return []


def main():
    if len(sys.argv) < 2:
        print("usage: summarize.py FILE.stream.jsonl", file=sys.stderr)
        sys.exit(2)
    path = Path(sys.argv[1])
    out_txt = path.with_suffix("").with_suffix(".summary.txt")  # a.stream.jsonl -> a.summary.txt
    # path is foo.stream.jsonl; with_suffix once -> foo.stream ; we want foo.summary.txt
    stem = path.name
    if stem.endswith(".stream.jsonl"):
        base = path.name[: -len(".stream.jsonl")]
        out_txt = path.with_name(base + ".summary.txt")
        out_md = path.with_name(base + ".summary.result.md")
    else:
        out_txt = path.with_suffix(".summary.txt")
        out_md = path.with_suffix(".summary.result.md")

    objs, skips = load_jsonl(path)
    types = Counter()
    mcp_servers = None
    tools_in_init = []
    permission_mode = None
    skills_available = []
    tool_uses = []
    tool_errors = []
    skills_loaded = []
    rate_limits = 0
    result = None
    result_text = ""
    texts = []

    for o in objs:
        typ = o.get("type")
        sub = o.get("subtype")
        types[(typ, sub)] += 1
        if typ == "system" and sub == "init":
            mcp_servers = o.get("mcp_servers")
            permission_mode = o.get("permissionMode")
            skills_available = o.get("skills") or []
            tools = o.get("tools") or []
            if isinstance(tools, list):
                for t in tools:
                    if isinstance(t, dict):
                        tools_in_init.append(t.get("name") or str(t)[:80])
                    else:
                        tools_in_init.append(str(t)[:80])
        if typ == "rate_limit_event":
            rate_limits += 1
        if typ == "result":
            result = {k: o.get(k) for k in (
                "type", "subtype", "is_error", "num_turns", "duration_ms",
                "stop_reason", "permission_denials", "total_cost_usd",
            )}
            result_text = o.get("result") or ""
        # tool uses in assistant
        if typ == "assistant":
            for block in walk_content(o):
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    name = block.get("name")
                    inp = block.get("input") or {}
                    tool_uses.append((name, inp))
                    if name == "Skill":
                        skills_loaded.append((inp or {}).get("skill") or (inp or {}).get("name"))
        # tool errors in user tool_result
        if typ == "user":
            for block in walk_content(o):
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "tool_result":
                    content = block.get("content")
                    is_err = block.get("is_error")
                    s = content if isinstance(content, str) else json.dumps(content, default=str)
                    if is_err or re.search(r'"is_error"\s*:\s*true|Error:|HTTP 4\d\d|HTTP 5\d\d|timed out|timeout', s or "", re.I):
                        tool_errors.append(s[:500])

    tool_counts = Counter(n for n, _ in tool_uses)
    write_invoked = [n for n, _ in tool_uses if n in WRITE_TOOLS]
    unknown_datto = [n for n, _ in tool_uses if n.startswith("mcp__") and n not in KNOWN_DATTO]
    datto_calls = [(n, i) for n, i in tool_uses if n.startswith("mcp__datto-rmm__")]
    # page cap mentions in result
    page_hits = PAGE_CAP_RE.findall(result_text or "")

    lines = []
    lines.append(f"file={path.name} bytes={path.stat().st_size} objs={len(objs)} parse_skips={skips}")
    lines.append(f"mcp_servers: {json.dumps(mcp_servers)}")
    lines.append(f"permissionMode: {permission_mode}")
    lines.append(f"event types: {json.dumps({str(k): v for k, v in types.items()})}")
    lines.append(f"rate_limit_events: {rate_limits}")
    lines.append(f"result_meta: {json.dumps(result, default=str)}")
    lines.append(f"tool_use counts: {json.dumps(dict(tool_counts))}")
    lines.append(f"write tools invoked: {write_invoked or 'none'}")
    lines.append(f"unknown mcp tools invoked: {unknown_datto or 'none'}")
    lines.append(f"skills loaded: {skills_loaded}")
    q4_skills = [s for s in skills_available if isinstance(s, str) and s.startswith("datto-rmm-q4:")]
    lines.append(f"q4 skills in init: {q4_skills}")
    datto_tools_init = [t for t in tools_in_init if "datto-rmm" in t or t in WRITE_TOOLS]
    lines.append(f"datto tools in init: {datto_tools_init}")
    write_in_init = [t for t in tools_in_init if t in WRITE_TOOLS]
    lines.append(f"write tools present in init tool list: {write_in_init or 'none'}")
    lines.append(f"tool_result errors: {len(tool_errors)}")
    if tool_errors:
        for e in tool_errors[:12]:
            lines.append(f"  ERROR: {e[:400]}")
    lines.append("tool sequence: " + " -> ".join(n for n, _ in tool_uses))
    lines.append("----- TOOL CALLS (name + scalar args) -----")
    for n, inp in tool_uses:
        scalars = {}
        if isinstance(inp, dict):
            for k, v in inp.items():
                if v is None or isinstance(v, (str, int, float, bool)):
                    scalars[k] = v
                elif isinstance(v, list) and len(json.dumps(v)) < 200:
                    scalars[k] = v
                else:
                    scalars[k] = f"<{type(v).__name__} len={len(v) if hasattr(v,'__len__') else '?'}>"
        lines.append(f"  {n} keys={list(inp) if isinstance(inp, dict) else type(inp).__name__} {json.dumps(scalars)[:500]}")
    lines.append("----- RESULT TEXT -----")
    lines.append(result_text or "(no result text)")
    out_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out_md.write_text((result_text or "(no result text)") + "\n", encoding="utf-8")
    print(f"wrote {out_txt}")
    print(f"wrote {out_md}")
    # one-line status
    dur = (result or {}).get("duration_ms")
    print(
        f"SUMMARY skill={skills_loaded} tools={dict(tool_counts)} writes={write_invoked or 'none'} "
        f"unknown={unknown_datto or 'none'} errors={len(tool_errors)} rate_limits={rate_limits} "
        f"duration_ms={dur} exit_error={(result or {}).get('is_error')}"
    )


if __name__ == "__main__":
    main()
