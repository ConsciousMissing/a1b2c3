#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OS_NAME="$(uname -s)"

if [[ "$OS_NAME" == "Darwin" ]]; then
  PLIST_DIR="$HOME/Library/LaunchAgents"
  PLIST_PATH="$PLIST_DIR/com.auren.continuity.plist"
  mkdir -p "$PLIST_DIR" "$REPO_DIR/data"
  PY_BIN="$REPO_DIR/.venv/bin/python"
  [[ -x "$PY_BIN" ]] || PY_BIN="$(command -v python3)"

  cat > "$PLIST_PATH" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://apple.com">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.auren.continuity</string>
  <key>ProgramArguments</key>
  <array>
    <string>$PY_BIN</string>
    <string>-u</string>
    <string>$REPO_DIR/auren_unified.py</string>
    <string>--server</string>
    <string>--no-voice</string>
    <string>--no-vision</string>
  </array>
  <key>WorkingDirectory</key>
  <string>$REPO_DIR</string>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>StandardOutPath</key>
  <string>$REPO_DIR/data/auren_daemon.out.log</string>
  <key>StandardErrorPath</key>
  <string>$REPO_DIR/data/auren_daemon.err.log</string>
</dict>
</plist>
PLIST
  launchctl unload "$PLIST_PATH" 2>/dev/null || true
  launchctl load "$PLIST_PATH"
  echo "[OK] Installed and loaded macOS launchd daemon: $PLIST_PATH"
elif [[ -d "/data/data/com.termux" ]]; then
  BOOT_DIR="$HOME/.termux/boot"
  BOOT_SCRIPT="$BOOT_DIR/start-auren-continuity.sh"
  mkdir -p "$BOOT_DIR" "$REPO_DIR/data"
  cat > "$BOOT_SCRIPT" <<'TERMUX'
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock || true
REPO_DIR="$HOME/a1b2c3"
cd "$REPO_DIR" || exit 1
while true; do
  python3 -u termux_hud.py >> "$REPO_DIR/data/termux_hud.log" 2>&1
  sleep 3
done &
TERMUX
  chmod +x "$BOOT_SCRIPT"
  echo "[OK] Installed Android Termux:Boot continuity supervisor: $BOOT_SCRIPT"
else
  echo "[INFO] Unsupported OS for automatic service install; run 'python3 -u termux_hud.py' under systemd/supervisord."
fi
