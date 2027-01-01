#!/data/data/com.termux/files/usr/bin/bash
set -e
echo "[1/3] Checking Termux Ollama installation..."
if ! command -v ollama >/dev/null 2>&1; then
    pkg update -y && pkg install -y ollama
fi

echo "[2/3] Ensuring Ollama daemon is running..."
if ! curl -s http://127.0.0 >/dev/null 2>&1; then
    nohup ollama serve > $HOME/.auren/ollama_serve.log 2>&1 &
    sleep 2
fi

echo "[3/3] Checking recommended lightweight Android models..."
ollama list || true
echo "To pull models on Wi-Fi: ollama pull llama3.2:1b && ollama pull qwen2.5-coder:3b"
