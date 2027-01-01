#!/usr/bin/env bash
set -euo pipefail

PHONE_URL="${AUREN_PHONE_URL:-http://100.64.0.11:8765}"   # Android Tailscale IP + Pocket HUD port
MAC_PORT="${AUREN_MAC_PORT:-8765}"
OLLAMA_URL="${OLLAMA_HOST_URL:-http://127.0.0.1:11434}"
INTERVAL_SEC="${AUREN_HIVE_HEARTBEAT:-30}"
TOKEN_FILE="${HOME}/.auren/hud.token"
HUD_TOKEN="${AUREN_HUD_TOKEN:-}"

if [[ -z "$HUD_TOKEN" && -f "$TOKEN_FILE" ]]; then
  HUD_TOKEN="$(cat "$TOKEN_FILE")"
fi

if [[ -z "$HUD_TOKEN" ]]; then
  echo "[M35 macOS Worker] Set AUREN_HUD_TOKEN or copy ~/.auren/hud.token from your Android phone."
  exit 1
fi

# Auto-detect MacBook Tailscale IPv4 address if not explicitly set
MAC_TAILSCALE_IP="${AUREN_MAC_TAILSCALE_IP:-}"
if [[ -z "$MAC_TAILSCALE_IP" ]] && command -v tailscale >/dev/null 2>&1; then
  MAC_TAILSCALE_IP="$(tailscale ip -4 2>/dev/null | head -n 1 || true)"
fi
MAC_TAILSCALE_IP="${MAC_TAILSCALE_IP:-127.0.0.1}"
MAC_ENDPOINT="http://${MAC_TAILSCALE_IP}:${MAC_PORT}"
NODE_ID="${AUREN_MAC_NODE_ID:-macos-$(hostname -s 2>/dev/null || echo workstation)}"

echo "[M35 macOS Worker] Node=${NODE_ID} | Endpoint=${MAC_ENDPOINT} -> Phone=${PHONE_URL}"

while true; do
  MAX_PARAM_B="$(python3 - <<PY
import json, urllib.request

max_b = 32.0
try:
    with urllib.request.urlopen("${OLLAMA_URL}/api/tags", timeout=2) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        detected = []
        for m in data.get("models", []):
            psize = str(m.get("details", {}).get("parameter_size", "")).upper()
            if psize.endswith("B"):
                try:
                    detected.append(float(psize[:-1]))
                except ValueError:
                    pass
        if detected:
            max_b = max(detected)
except Exception:
    pass
print(max_b)
PY
)"

  PAYLOAD="$(cat <<JSON
{
  "node_id": "${NODE_ID}",
  "role": "macos_workstation",
  "endpoint": "${MAC_ENDPOINT}",
  "capabilities": ["heavy_compute", "code_generation", "deep_rag", "32b_reasoning"],
  "max_param_b": ${MAX_PARAM_B}
}
JSON
)"

  if curl -skf -X POST "${PHONE_URL}/api/v35/hive/register" \
    -H "Authorization: Bearer ${HUD_TOKEN}" \
    -H "Content-Type: application/json" \
    -d "${PAYLOAD}" >/dev/null; then
    echo "[M35 macOS Worker] Heartbeat OK (${MAX_PARAM_B}B models advertised)"
  else
    echo "[M35 macOS Worker] Warning: Unable to reach Android HUD at ${PHONE_URL}; retrying in ${INTERVAL_SEC}s..."
  fi

  sleep "${INTERVAL_SEC}"
done
