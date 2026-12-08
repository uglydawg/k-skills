#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/.volta/bin:$PATH"

# Never leak or inherit provider keys into this work.
unset NVIDIA_API_KEY OPENAI_API_KEY ANTHROPIC_API_KEY 2>/dev/null || true
unset SKILL_EVAL_LLM_API_KEY SKILL_EVAL_EMBEDDING_API_KEY 2>/dev/null || true
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY 2>/dev/null || true

ROOT="$HOME/dev/kaseya/skill-eval"
SRC_DEV="$HOME/dev/kaseya/skills-dev"
SRC_MCP="$HOME/dev/kaseya/mcp-servers"
RUNS="$ROOT/runs/2026-11-30"
INPUTS="$ROOT/inputs"
COLL="$INPUTS/collection"
LOG="$RUNS/bootstrap.log"

mkdir -p "$RUNS" "$COLL/draft" "$COLL/released" "$INPUTS/plugin-zips-extract" "$INPUTS/released-plugins"

exec > >(tee -a "$LOG") 2>&1
echo "=== bootstrap start $(date -Is) ==="
echo "user=$(whoami) host=$(hostname) pwd=$(pwd)"

# --- copy drafts (never .env, never write back) ---
copy_tree() {
  local src="$1" dest="$2"
  mkdir -p "$dest"
  rsync -a --delete \
    --exclude '.env' --exclude '.env.*' --exclude '.git/' \
    --exclude '__pycache__/' --exclude '.DS_Store' \
    "$src" "$dest"
}

echo "--- copying drafts ---"
for d in q4-2026 q1-2027-phase-1 q1-2027-phase-2 backlog; do
  copy_tree "$SRC_DEV/$d/" "$COLL/draft/$d/"
done
# _shared for references only; should not contain SKILL.md
copy_tree "$SRC_DEV/_shared/" "$COLL/draft/_shared/"

echo "--- unpacking released plugins into scratch ---"
EXTRACT="$INPUTS/plugin-zips-extract"
rm -rf "$EXTRACT"
mkdir -p "$EXTRACT/datto-rmm" "$EXTRACT/autotask" "$EXTRACT/itglue"
unzip -o -q "$SRC_MCP/RMM/Datto-RMM-plugin-0.1.0.zip" -d "$EXTRACT/datto-rmm"
unzip -o -q "$SRC_MCP/AUTOTASK/autotask-plugin-0.1.0.zip" -d "$EXTRACT/autotask"
unzip -o -q "$SRC_MCP/ITGLUE/itglue-plugin-0.2.0.zip" -d "$EXTRACT/itglue"

# Keep a copy of each plugin tree for harness/plugin checks
rsync -a --delete "$EXTRACT/datto-rmm/" "$INPUTS/released-plugins/datto-rmm/"
rsync -a --delete "$EXTRACT/autotask/" "$INPUTS/released-plugins/autotask/"
rsync -a --delete "$EXTRACT/itglue/" "$INPUTS/released-plugins/itglue/"

# Locate SKILL.md folders and copy into collection/released/<product>/<skill>
copy_released_skills() {
  local product="$1" root="$2"
  local dest="$COLL/released/$product"
  mkdir -p "$dest"
  # Find skill directories (folder containing SKILL.md)
  while IFS= read -r skillmd; do
    local sdir
    sdir="$(dirname "$skillmd")"
    local name
    name="$(basename "$sdir")"
    rsync -a --delete "$sdir/" "$dest/$name/"
  done < <(find "$root" -type f -name 'SKILL.md' | sort)
}

copy_released_skills datto-rmm "$EXTRACT/datto-rmm"
copy_released_skills autotask "$EXTRACT/autotask"
copy_released_skills itglue "$EXTRACT/itglue"

echo "--- skill counts ---"
echo -n "drafts: "; find "$COLL/draft" -type f -name SKILL.md | wc -l
echo -n "released: "; find "$COLL/released" -type f -name SKILL.md | wc -l
echo -n "total: "; find "$COLL" -type f -name SKILL.md | wc -l
echo "released layout:"
find "$COLL/released" -type f -name SKILL.md | sort
echo "plugin extract tops:"
find "$EXTRACT" -maxdepth 3 -type d | head -80

# Guard: no .env copied
if find "$ROOT/inputs" -name '.env' -o -name '.env.*' | grep -q .; then
  echo "ERROR: .env leaked into inputs" >&2
  find "$ROOT/inputs" -name '.env' -o -name '.env.*'
  exit 1
fi

# --- venv + install ---
echo "--- creating venv ---"
if [ ! -x "$ROOT/.venv/bin/python" ]; then
  python3.12 -m venv "$ROOT/.venv"
fi
# shellcheck disable=SC1091
source "$ROOT/.venv/bin/activate"
python -m pip install --upgrade pip
echo "--- installing skillevaluator[tier2,security] ---"
python -m pip install --upgrade "skillevaluator[tier2,security]"
echo "--- version ---"
skillevaluator --version
python -c "import importlib.metadata as m; print('pkg', m.version('skillevaluator'))"

# --- local ollama embeddings only (no chat model) ---
echo "--- ollama container ---"
if docker ps -a --format '{{.Names}}' | grep -qx skill-eval-ollama; then
  docker start skill-eval-ollama >/dev/null || true
else
  docker run -d --name skill-eval-ollama -p 127.0.0.1:11434:11434 ollama/ollama
fi

echo "waiting for ollama..."
for i in $(seq 1 60); do
  if curl -sf http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
    echo "ollama ready after ${i}s"
    break
  fi
  sleep 2
done
if ! curl -sf http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "ERROR: ollama did not become ready" >&2
  docker logs skill-eval-ollama | tail -50
  exit 1
fi

echo "--- pulling nomic-embed-text (embeddings only; no chat model) ---"
docker exec skill-eval-ollama ollama pull nomic-embed-text
docker exec skill-eval-ollama ollama list

echo "=== bootstrap done $(date -Is) ==="
