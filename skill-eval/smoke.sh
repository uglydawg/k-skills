#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"
unset NVIDIA_API_KEY OPENAI_API_KEY ANTHROPIC_API_KEY SKILL_EVAL_LLM_API_KEY SKILL_EVAL_EMBEDDING_API_KEY AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY 2>/dev/null || true
source /home/ubuntu/dev/kaseya/skill-eval/.venv/bin/activate

RUNS="$HOME/dev/kaseya/skill-eval/runs/2026-11-30"
mkdir -p "$RUNS/smoke"

echo "=== install optional semgrep (local scanner) ==="
if ! command -v semgrep >/dev/null 2>&1 && ! uv tool list 2>/dev/null | grep -q semgrep; then
  uv tool install semgrep || echo "WARN: semgrep install failed; continuing"
fi
skillevaluator doctor --tier 1 --checks security,code-integrity,dependency || true

SKILL="$HOME/dev/kaseya/skill-eval/inputs/collection/released/datto-rmm/drmm-device-quick-look"
echo "=== smoke validate --tiers 1 --no-llm ==="
skillevaluator validate "$SKILL" --tiers 1 --no-llm --type skill \
  -r json,html,markdown,cli \
  -o "$RUNS/smoke/tier1-quick-look" || true

echo "=== smoke harness-check claude-code headless ==="
skillevaluator harness-check "$SKILL" --harness claude-code --headless --context-tokens 200000 \
  --json "$RUNS/smoke/harness-quick-look.json" || true

echo "=== smoke outputs ==="
find "$RUNS/smoke" -type f | sort
echo "=== git status of source repos (must be clean of our writes) ==="
git -C "$HOME/dev/kaseya/skills-dev" status --short | head || true
git -C "$HOME/dev/kaseya/mcp-servers" status --short | head || true
