#!/bin/bash
# Run the 12 Autotask cases against the hosted MCP. Usage: run-all.sh [env-file] [case-id...]
set -uo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"
ROOT="$(cd "$(dirname "$0")" && pwd)"
ENVF="${1:-$HOME/.config/kaseya/autotask.env}"; shift || true
set -a; . "$ENVF"; set +a
: "${AUTOTASK_USERNAME:?missing}" "${AUTOTASK_SECRET:?missing}"
# Preflight: claude expands ${VARS} in --mcp-config and makes one read call.
timeout 180 claude -p "Call mcp__autotask__count_entities once with entity Tickets. Reply only: TICKETS=<count>." \
  --mcp-config "$ROOT/mcp-config/autotask-http.json" --strict-mcp-config \
  --allowedTools mcp__autotask__count_entities 2>&1 | tail -3 | tee "$ROOT/transcripts/STATUS.txt"
if [ $# -gt 0 ]; then ids=("$@"); else mapfile -t ids < <(cut -f1 "$ROOT/cases.tsv"); fi
for id in "${ids[@]}"; do "$ROOT/run-case.sh" "$id" || echo "case $id exit $?"; done
echo "ALL DONE $(date -Iseconds)" | tee -a "$ROOT/transcripts/STATUS.txt"
