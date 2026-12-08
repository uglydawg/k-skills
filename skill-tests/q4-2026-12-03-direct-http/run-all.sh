#!/bin/bash
# Direct-HTTP (no bridge) run of the 6 RSIT cases. Run in your own terminal.
set -uo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"
ROOT="$(cd "$(dirname "$0")" && pwd)"

# Optional arg: path to a KEY=value file holding DRMM_API_KEY / DRMM_API_SECRET.
if [ -n "${1:-}" ]; then
  [ -r "$1" ] || { echo "cannot read $1"; exit 1; }
  set -a; . "$1"; set +a
fi
DRMM_MCP_PLATFORM="${DRMM_MCP_PLATFORM:-vidal}"
[ -n "${DRMM_API_KEY:-}" ] || { read -rsp "API key: " DRMM_API_KEY; echo; }
[ -n "${DRMM_API_SECRET:-}" ] || { read -rsp "API secret: " DRMM_API_SECRET; echo; }
export DRMM_MCP_PLATFORM DRMM_API_KEY DRMM_API_SECRET
URL="https://mcp.${DRMM_MCP_PLATFORM}.rmm.datto.com/mcp"

# Preflight 1: hosted server answers initialize with these headers (no claude).
INIT='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"preflight","version":"0"}}}'
CODE=$(curl -s -o "$ROOT/transcripts/preflight-init.txt" -w '%{http_code}' \
  -X POST "$URL" -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H @<(printf 'x-drmm-api-key: %s\nx-drmm-api-secret: %s\n' \
    "$DRMM_API_KEY" "$DRMM_API_SECRET") \
  --data "$INIT")
echo "PREFLIGHT initialize HTTP $CODE ($URL)" | tee "$ROOT/transcripts/STATUS.txt"
[ "$CODE" = 200 ] || { echo "Server rejected initialize; see transcripts/preflight-init.txt"; exit 1; }

# Preflight 2: claude expands ${VARS} in --mcp-config and lists sites.
timeout 180 claude -p "Call mcp__datto-rmm__list_sites once. Reply only: SITES=<total or count>." \
  --mcp-config "$ROOT/mcp-config/datto-rmm-http.json" --strict-mcp-config \
  --allowedTools mcp__datto-rmm__list_sites 2>&1 | tail -3 | tee -a "$ROOT/transcripts/STATUS.txt"

while IFS=$'\t' read -r id _; do
  "$ROOT/run-case.sh" "$id" || echo "case $id exit $?"
done < "$ROOT/cases.tsv"
echo "ALL DONE $(date -Iseconds)" | tee -a "$ROOT/transcripts/STATUS.txt"
