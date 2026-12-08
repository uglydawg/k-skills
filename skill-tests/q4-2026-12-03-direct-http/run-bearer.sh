#!/bin/bash
# Bearer-token run of the 6 RSIT cases. Usage: run-bearer.sh /path/to/file
# File must define ACCESS_TOKEN. Output goes to transcripts-bearer/.
set -uo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"
ROOT="$(cd "$(dirname "$0")" && pwd)"
[ -r "${1:-}" ] || { echo "usage: $0 /path/to/file-with-ACCESS_TOKEN"; exit 1; }
set -a; . "$1"; set +a
export DRMM_MCP_PLATFORM="${DRMM_MCP_PLATFORM:-vidal}"
# Fresh token when key+secret are present (tokens expire after 100 hours).
# Password grant, client public-client:public, per Datto RMM API v2 docs.
if [ -n "${DRMM_API_KEY:-}" ] && [ -n "${DRMM_API_SECRET:-}" ]; then
  ACCESS_TOKEN=$(curl -s -u public-client:public \
    "https://${DRMM_MCP_PLATFORM}-api.centrastage.net/auth/oauth/token" \
    --data-urlencode grant_type=password \
    --data-urlencode "username@"<(printf %s "$DRMM_API_KEY") \
    --data-urlencode "password@"<(printf %s "$DRMM_API_SECRET") \
    | python3 -c 'import sys,json; print(json.load(sys.stdin).get("access_token",""))')
  echo "Fetched new token: ${ACCESS_TOKEN:+yes}${ACCESS_TOKEN:-NO}"
fi
[ -n "${ACCESS_TOKEN:-}" ] || { echo "ACCESS_TOKEN not set by $1"; exit 1; }
export ACCESS_TOKEN
export MCP_CONFIG="$ROOT/mcp-config/datto-rmm-bearer.json"
export OUT_DIR="$ROOT/transcripts-bearer"
mkdir -p "$OUT_DIR"
URL="https://mcp.${DRMM_MCP_PLATFORM}.rmm.datto.com/mcp"

# Preflight: list_sites over raw HTTP with the bearer token (no claude).
CALL='{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_sites","arguments":{}}}'
CODE=$(curl -s -o "$OUT_DIR/preflight-call.txt" -w '%{http_code}' \
  -X POST "$URL" -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H @<(printf 'Authorization: Bearer %s\n' "$ACCESS_TOKEN") \
  --data "$CALL")
AUTHERR=$(grep -c auth_error "$OUT_DIR/preflight-call.txt")
echo "PREFLIGHT list_sites HTTP $CODE auth_error=$AUTHERR ($URL)" \
  | tee "$OUT_DIR/STATUS.txt"
if [ "$CODE" != 200 ] || [ "$AUTHERR" != 0 ]; then
  echo "Token rejected (expired?). See $OUT_DIR/preflight-call.txt"; exit 1
fi

while IFS=$'\t' read -r id _; do
  "$ROOT/run-case.sh" "$id" || echo "case $id exit $?"
done < "$ROOT/cases.tsv"
echo "ALL DONE $(date -Iseconds)" | tee -a "$OUT_DIR/STATUS.txt"
