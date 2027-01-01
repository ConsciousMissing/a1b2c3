#!/usr/bin/env bash
set -euo pipefail
mkdir -p ~/.auren

if ! command -v ollama >/dev/null 2>&1; then
    echo "[Ollama] 'ollama' binary not installed in Termux. Install via: pkg install ollama"
    exit 1
fi

if pgrep -x "ollama" >/dev/null 2>&1; then
    echo "[Ollama] Already running on http://127.0.0.1:11434"
else
    echo "[Ollama] Starting background daemon on 127.0.0.1:11434 ..."
    OLLAMA_HOST=127.0.0.1:11434 \
    OLLAMA_NO_CLOUD=1 \
    OLLAMA_MAX_LOADED_MODELS=2 \
    OLLAMA_NUM_PARALLEL=1 \
    OLLAMA_KEEP_ALIVE=2m \
    nohup ollama serve > ~/.auren/ollama.log 2>&1 &
    sleep 2
fi

ollama pull nomic-embed-text || true
ollama pull llama3.2:1b || true
echo "[Ollama] Ready -> logs at ~/.auren/ollama.log"
