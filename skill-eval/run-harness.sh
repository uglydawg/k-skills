#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"
unset NVIDIA_API_KEY OPENAI_API_KEY ANTHROPIC_API_KEY SKILL_EVAL_LLM_API_KEY SKILL_EVAL_EMBEDDING_API_KEY AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY 2>/dev/null || true
source /home/ubuntu/dev/kaseya/skill-eval/.venv/bin/activate

ROOT="$HOME/dev/kaseya/skill-eval"
COLL="${COLL:-$ROOT/inputs/collection}"
RUNS="${RUNS:-$ROOT/runs/2026-11-30}"
mkdir -p "$RUNS/harness" "$RUNS/logs"

echo "=== harness-check help (options) ===" | tee "$RUNS/logs/harness-retry.log"
skillevaluator harness-check --help | sed -n '1,80p' | tee -a "$RUNS/logs/harness-retry.log"

echo "=== harness-check claude-code headless collection $(date -Is) ===" | tee -a "$RUNS/logs/harness-retry.log"
set +e
skillevaluator harness-check "$COLL" \
  --harness claude-code \
  --headless \
  --context-tokens 200000 \
  --json "$RUNS/harness/claude-code-headless.json" \
  >> "$RUNS/logs/harness-retry.log" 2>&1
echo "claude-headless exit=$?" | tee -a "$RUNS/logs/harness-retry.log"
set -e

echo "=== harness-check all harnesses collection $(date -Is) ===" | tee -a "$RUNS/logs/harness-retry.log"
set +e
skillevaluator harness-check "$COLL" \
  --json "$RUNS/harness/all-harnesses.json" \
  >> "$RUNS/logs/harness-retry.log" 2>&1
echo "all-harnesses exit=$?" | tee -a "$RUNS/logs/harness-retry.log"
set -e

# plugin roots
declare -A ROOTS
ROOTS[datto-rmm]="$ROOT/inputs/released-plugins/datto-rmm"
ROOTS[autotask]="$ROOT/inputs/released-plugins/autotask"
if [ -d "$ROOT/inputs/released-plugins/itglue/itglue-plugin" ]; then
  ROOTS[itglue]="$ROOT/inputs/released-plugins/itglue/itglue-plugin"
else
  ROOTS[itglue]="$ROOT/inputs/released-plugins/itglue"
fi

for plugin in datto-rmm autotask itglue; do
  root="${ROOTS[$plugin]}"
  echo "=== harness-check plugin $plugin at $root $(date -Is) ===" | tee -a "$RUNS/logs/harness-retry.log"
  set +e
  skillevaluator harness-check "$root" \
    --harness claude-code --headless --context-tokens 200000 \
    --json "$RUNS/harness/plugin-${plugin}-claude-headless.json" \
    >> "$RUNS/logs/harness-retry.log" 2>&1
  echo "plugin $plugin exit=$?" | tee -a "$RUNS/logs/harness-retry.log"
  set -e
done

ls -la "$RUNS/harness"
echo "=== done $(date -Is) ==="
