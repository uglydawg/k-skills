#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"
unset NVIDIA_API_KEY OPENAI_API_KEY ANTHROPIC_API_KEY SKILL_EVAL_LLM_API_KEY SKILL_EVAL_EMBEDDING_API_KEY AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY 2>/dev/null || true

source /home/ubuntu/dev/kaseya/skill-eval/.venv/bin/activate

ROOT="$HOME/dev/kaseya/skill-eval"
COLL="$ROOT/inputs/collection"
RUNS="$ROOT/runs/2026-11-30"
mkdir -p "$RUNS/tier1" "$RUNS/harness" "$RUNS/logs"

# Snapshot source trees so we can prove we did not write into them
{
  echo "=== source snapshot before tier1 $(date -Is) ==="
  find "$HOME/dev/kaseya/skills-dev" "$HOME/dev/kaseya/mcp-servers" -printf '%p %T@\n' 2>/dev/null | sort > "$RUNS/logs/source-mtimes-before-tier1.txt"
  echo "skills-dev files: $(wc -l < "$RUNS/logs/source-mtimes-before-tier1.txt")"
} > "$RUNS/logs/tier1-preflight.log" 2>&1

echo "=== validate collection --tiers 1 --no-llm $(date -Is) ===" | tee "$RUNS/logs/tier1-validate.log"
# Use 4 workers. Reports must stay under runs/.
set +e
skillevaluator validate "$COLL" \
  --tiers 1 \
  --no-llm \
  --type skill \
  --workers 4 \
  --harness claude-code,codex,copilot-cli,hermes,openclaw,opencode \
  -r json,html,markdown,cli \
  -o "$RUNS/tier1" \
  >> "$RUNS/logs/tier1-validate.log" 2>&1
VALIDATE_EC=$?
set -e
echo "validate exit=$VALIDATE_EC $(date -Is)" | tee -a "$RUNS/logs/tier1-validate.log"

echo "=== harness-check claude-code headless $(date -Is) ===" | tee "$RUNS/logs/harness-claude-headless.log"
set +e
skillevaluator harness-check "$COLL" \
  --type skill \
  --harness claude-code \
  --headless \
  --context-tokens 200000 \
  --json "$RUNS/harness/claude-code-headless.json" \
  >> "$RUNS/logs/harness-claude-headless.log" 2>&1
H1=$?
set -e
echo "harness claude-headless exit=$H1 $(date -Is)" | tee -a "$RUNS/logs/harness-claude-headless.log"

echo "=== harness-check all harnesses default $(date -Is) ===" | tee "$RUNS/logs/harness-all.log"
set +e
skillevaluator harness-check "$COLL" \
  --type skill \
  --json "$RUNS/harness/all-harnesses.json" \
  >> "$RUNS/logs/harness-all.log" 2>&1
H2=$?
set -e
echo "harness all exit=$H2 $(date -Is)" | tee -a "$RUNS/logs/harness-all.log"

# Also check each released plugin as a plugin target (proper skills/ layout)
for plugin in datto-rmm autotask itglue; do
  src="$ROOT/inputs/released-plugins/$plugin"
  # prefer plugin root that contains .claude-plugin or skills/
  if [ -d "$src/.claude-plugin" ] || [ -d "$src/skills" ]; then
    root="$src"
  else
    root="$(find "$src" -type d -name '.claude-plugin' -printf '%h\n' | head -1)"
  fi
  echo "=== harness-check plugin $plugin at $root $(date -Is) ===" | tee -a "$RUNS/logs/harness-plugins.log"
  set +e
  skillevaluator harness-check "$root" --type plugin \
    --harness claude-code --headless --context-tokens 200000 \
    --json "$RUNS/harness/plugin-${plugin}-claude-headless.json" \
    >> "$RUNS/logs/harness-plugins.log" 2>&1
  echo "plugin $plugin harness exit=$?" | tee -a "$RUNS/logs/harness-plugins.log"
  set -e
done

echo "=== outputs ==="
find "$RUNS/tier1" "$RUNS/harness" -type f | sort
echo "=== done $(date -Is) validate=$VALIDATE_EC h1=$H1 h2=$H2 ==="
exit 0
