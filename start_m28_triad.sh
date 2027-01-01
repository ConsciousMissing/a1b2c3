#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
export AUREN_NO_AI="${AUREN_NO_AI:-1}"
export AUREN_NO_DOCKER="${AUREN_NO_DOCKER:-1}"

echo "[Auren M28] Starting Unified Brain-Heart-Soul Triad Cortex on http://127.0.0.1:8028 ..."
if command -v termux-open-url >/dev/null 2>&1; then
  (sleep 2 && termux-open-url "http://127.0.0.1:8028") &
fi

exec python orchestrator.py
