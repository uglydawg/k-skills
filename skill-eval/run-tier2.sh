#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"
# No remote provider keys. Embeddings stay on localhost Ollama.
unset NVIDIA_API_KEY OPENAI_API_KEY ANTHROPIC_API_KEY AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY 2>/dev/null || true
unset SKILL_EVAL_LLM_API_KEY SKILL_EVAL_LLM_PROVIDER SKILL_EVAL_LLM_BASE_URL SKILL_EVAL_LLM_MODEL 2>/dev/null || true

export SKILL_EVAL_EMBEDDING_PROVIDER=openai-compatible
export SKILL_EVAL_EMBEDDING_BASE_URL=http://127.0.0.1:11434/v1
export SKILL_EVAL_EMBEDDING_MODEL=nomic-embed-text
export SKILL_EVAL_EMBEDDING_API_KEY=local-no-key

source /home/ubuntu/dev/kaseya/skill-eval/.venv/bin/activate

ROOT="$HOME/dev/kaseya/skill-eval"
COLL="${COLL:-$ROOT/inputs/collection}"
RUNS="${RUNS:-$ROOT/runs/2026-11-30}"
mkdir -p "$RUNS/tier2" "$RUNS/logs"

echo "=== ollama health ===" | tee "$RUNS/logs/tier2-similarity.log"
curl -sf http://127.0.0.1:11434/api/tags | python -c 'import sys,json; d=json.load(sys.stdin); print([m.get("name") for m in d.get("models",[])])' | tee -a "$RUNS/logs/tier2-similarity.log"

echo "=== doctor tier2 (no --verify-models first) $(date -Is) ===" | tee -a "$RUNS/logs/tier2-similarity.log"
set +e
skillevaluator doctor --tier 2 >> "$RUNS/logs/tier2-similarity.log" 2>&1
echo "doctor exit=$?" | tee -a "$RUNS/logs/tier2-similarity.log"
set -e

# similarity-check uses embeddings only (no chat). Full-body stays local.
echo "=== similarity-check full-body $(date -Is) ===" | tee -a "$RUNS/logs/tier2-similarity.log"
set +e
skillevaluator similarity-check "$COLL" \
  --type skill \
  --full-body \
  --save-catalog "$RUNS/tier2/skill-catalog-full-body.json" \
  -r json,html,markdown,cli \
  -o "$RUNS/tier2/full-body" \
  >> "$RUNS/logs/tier2-similarity.log" 2>&1
FB=$?
set -e
echo "full-body exit=$FB $(date -Is)" | tee -a "$RUNS/logs/tier2-similarity.log"

echo "=== similarity-check descriptions only $(date -Is) ===" | tee -a "$RUNS/logs/tier2-similarity.log"
set +e
skillevaluator similarity-check "$COLL" \
  --type skill \
  --save-catalog "$RUNS/tier2/skill-catalog-descriptions.json" \
  -r json,html,markdown,cli \
  -o "$RUNS/tier2/descriptions" \
  >> "$RUNS/logs/tier2-similarity.log" 2>&1
DESC=$?
set -e
echo "descriptions exit=$DESC $(date -Is)" | tee -a "$RUNS/logs/tier2-similarity.log"

echo "=== outputs ==="
find "$RUNS/tier2" -type f | sort
echo "=== skipped: intra-skill context-optimization-check / tier2 PATH / dedup-scan (need a chat LLM). ==="
echo "=== done $(date -Is) full-body=$FB descriptions=$DESC ==="
exit 0
