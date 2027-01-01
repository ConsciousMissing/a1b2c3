#!/usr/bin/env bash
set -euo pipefail

INTERVAL_SEC="${AUREN_SENSOR_INTERVAL:-15}"
HOME_SSID="${AUREN_HOME_SSID:-HomeWiFi}"
HUD_URL="${AUREN_HUD_URL:-http://127.0.0.1:8765}"
TOKEN_FILE="${HOME}/.auren/hud.token"

if [[ ! -f "$TOKEN_FILE" ]]; then
  echo "[M34 Sensor Loop] Missing $TOKEN_FILE; start Pocket HUD first."
  exit 1
fi

HUD_TOKEN="$(cat "$TOKEN_FILE")"
echo "[M34 Sensor Loop] Streaming Android sensor & hive heartbeats to ${HUD_URL} every ${INTERVAL_SEC}s..."

while true; do
  PAYLOAD="$(python3 - <<'PY'
import json, os, subprocess

home_ssid = os.getenv("AUREN_HOME_SSID", "HomeWiFi")
wifi_ssid = ""
lux = 120.0
accel_state = "stationary"

def run_cmd(cmd, timeout=3):
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=timeout)
        return json.loads(out.decode("utf-8"))
    except Exception:
        return {}

wifi_data = run_cmd(["termux-wifi-connectioninfo"])
if isinstance(wifi_data, dict):
    wifi_ssid = str(wifi_data.get("ssid", "")).strip('"')

sensor_data = run_cmd(["termux-sensor", "-n", "1", "-s", "light,accelerometer"], timeout=4)
if isinstance(sensor_data, dict):
    for key, val in sensor_data.items():
        low = key.lower()
        vals = val.get("values", []) if isinstance(val, dict) else []
        if "light" in low and vals:
            lux = float(vals[0])
        elif "accel" in low and len(vals) >= 3:
            mag = (vals[0]**2 + vals[1]**2 + vals[2]**2) ** 0.5
            if abs(mag - 9.81) > 1.8:
                accel_state = "walking"
            elif lux < 15.0:
                accel_state = "pocketed"

gps_zone = "home" if (wifi_ssid and wifi_ssid == home_ssid) else "unknown"

print(json.dumps({
    "host": "pocket_android",
    "wifi_ssid": wifi_ssid,
    "home_ssid": home_ssid,
    "lux": lux,
    "accel_state": accel_state,
    "gps_zone": gps_zone,
}))
PY
)"

  curl -sf -X POST "${HUD_URL}/api/v34/presence" \
    -H "Authorization: Bearer ${HUD_TOKEN}" \
    -H "Content-Type: application/json" \
    -d "${PAYLOAD}" >/dev/null || true

  curl -sf -X POST "${HUD_URL}/api/v35/hive/register" \
    -H "Authorization: Bearer ${HUD_TOKEN}" \
    -H "Content-Type: application/json" \
    -d "{\"node_id\":\"pocket_android\",\"role\":\"pocket_android\",\"endpoint\":\"${HUD_URL}\",\"capabilities\":[\"voice\",\"sensors\",\"hud\"],\"max_param_b\":3.0}" >/dev/null || true

  sleep "${INTERVAL_SEC}"
done
