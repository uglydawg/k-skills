#!/bin/bash
# Run one read-only claude -p test case. Usage: run-case.sh CASE_ID
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"

ROOT="$HOME/kaseya/skill-tests/q4-2026-12-04-autotask"
CASE_ID="${1:?case id required}"
PROMPT_FILE="$ROOT/prompts/${CASE_ID}.txt"
OUT_DIR="${OUT_DIR:-$ROOT/transcripts}"
mkdir -p "$OUT_DIR"

if [ ! -f "$PROMPT_FILE" ]; then
  echo "missing prompt $PROMPT_FILE" >&2
  exit 2
fi

TIMEOUT=1200
while IFS=$'\t' read -r id skill typ to; do
  if [ "$id" = "$CASE_ID" ]; then
    TIMEOUT="$to"
    break
  fi
done < "$ROOT/cases.tsv"

START=$(date +%Y-%m-%dT%H:%M:%S%z)
{
  echo "===== START $CASE_ID $START timeout=${TIMEOUT}s ====="
} | tee -a "$OUT_DIR/STATUS.txt" | tee "$OUT_DIR/${CASE_ID}.log"

cd "$ROOT"

# Prompt via stdin-ish: write to a temp without leaking into argv issues
# claude -p reads the argument; keep it as the file contents.
PROMPT=$(cat "$PROMPT_FILE")

set +e
timeout --kill-after=30s "${TIMEOUT}s" claude -p "$PROMPT" \
  --plugin-dir "$ROOT/plugin" \
  --mcp-config "${MCP_CONFIG:-$ROOT/mcp-config/autotask-http.json}" \
  --strict-mcp-config \
  --permission-mode bypassPermissions \
  --disallowedTools mcp__autotask__create_entity,mcp__autotask__update_entity,mcp__autotask__delete_entity,mcp__autotask__add_ticket_note,Write,Edit,NotebookEdit \
  --output-format stream-json \
  --verbose \
  --include-hook-events \
  > "$OUT_DIR/${CASE_ID}.stream.jsonl" \
  2> "$OUT_DIR/${CASE_ID}.stderr.log"
EC=$?
set -e

END=$(date +%Y-%m-%dT%H:%M:%S%z)
BYTES=0
if [ -f "$OUT_DIR/${CASE_ID}.stream.jsonl" ]; then
  BYTES=$(wc -c < "$OUT_DIR/${CASE_ID}.stream.jsonl")
fi
{
  echo "===== END $CASE_ID exit=$EC $END bytes=$BYTES ====="
} | tee -a "$OUT_DIR/STATUS.txt" | tee -a "$OUT_DIR/${CASE_ID}.log"

python3 "$ROOT/summarize.py" "$OUT_DIR/${CASE_ID}.stream.jsonl" || true
exit "$EC"
