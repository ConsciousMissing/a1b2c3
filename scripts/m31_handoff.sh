#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-}"
BOT_USER="${AUREN_BOT_USER:-unitree}"
BOT_HOST="${AUREN_BOT_HOST:-100.64.0.12}"
BOT_REPO_DIR="${AUREN_BOT_DIR:-~/a1b2c3}"
HUD_TOKEN="$(cat ~/.auren/hud.token)"

if [[ "$MODE" != "to-bot" && "$MODE" != "to-phone" ]]; then
  echo "Usage: $0 [to-bot|to-phone]"
  exit 1
fi

echo "[M31] Running BugShield pre-flight check..."
python3 scripts/bug_shield.py

if [[ "$MODE" == "to-bot" ]]; then
  echo "[M31] Syncing Auren SQLite memory & state to humanoid ($BOT_HOST)..."
  rsync -az ~/.auren/ "${BOT_USER}@${BOT_HOST}:~/.auren/"
  rsync -az auren_mind.db auren_state.db "${BOT_USER}@${BOT_HOST}:${BOT_REPO_DIR}/"

  echo "[M31] Transferring active embodiment lease -> humanoid_body..."
  curl -sk -X POST "https://127.0.0" \
    -H "Authorization: Bearer ${HUD_TOKEN}" \
    -H "Content-Type: application/json" \
    -d "{\"target_host\":\"humanoid_body\",\"target_endpoint\":\"https://${BOT_HOST}:8443\",\"arm_actuators\":false}"

  echo "[M31] Starting Auren server on humanoid compute..."
  ssh "${BOT_USER}@${BOT_HOST}" "cd ${BOT_REPO_DIR} && ./scripts/m28_sync_and_launch.sh"
  echo "[M31] Auren is now active on Humanoid Body (motors disarmed until HUD proposal_gate approval)."

elif [[ "$MODE" == "to-phone" ]]; then
  echo "[M31] Disarming humanoid actuators & pulling latest memory back to Android..."
  curl -sk -X POST "https://${BOT_HOST}:8443/api/v31/handoff" \
    -H "Authorization: Bearer ${HUD_TOKEN}" \
    -H "Content-Type: application/json" \
    -d '{"target_host":"pocket_android","target_endpoint":"https://127.0.0.1:8443","arm_actuators":false}' || true

  rsync -az "${BOT_USER}@${BOT_HOST}:~/.auren/" ~/.auren/
  rsync -az "${BOT_USER}@${BOT_HOST}:${BOT_REPO_DIR}/auren_mind.db" ./
  rsync -az "${BOT_USER}@${BOT_HOST}:${BOT_REPO_DIR}/auren_state.db" ./

  echo "[M31] Auren embodiment lease returned to Android Termux Pocket HUD."
fi
