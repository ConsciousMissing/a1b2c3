#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

MODEL="${OLLAMA_MODEL:-llama3.2:1b}"
URL="${OLLAMA_URL:-http://localhost:11434/api/chat}"

if command -v ollama >/dev/null 2>&1; then
    if ! curl -sf http://localhost:11434/api/tags >/dev/null 2>&1; then
        echo "[Auren] Starting background Ollama server..."
        ollama serve >/dev/null 2>&1 &
        sleep 3
    fi
else
    echo "[Auren] Warning: 'ollama' binary not found. Running in offline fallback mode."
fi

echo "[Auren] Launching runtime (Model: $MODEL)..."
OLLAMA_URL="$URL" OLLAMA_MODEL="$MODEL" python3 consciousness.py
