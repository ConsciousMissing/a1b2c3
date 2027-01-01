#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import json
import os
import threading
import time
import urllib.request
from http.server import ThreadingHTTPServer

os.environ["AUREN_HUD_ENFORCE_AUTH"] = "1"

import termux_hud
from core.hud_auth import get_or_create_hud_token
from core.m31_ros2_safety_adapter import ROS2HumanoidSafetyAdapter

def api_call(base_url: str, path: str, token: str, payload: dict = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        base_url + path,
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST" if payload is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main() -> int:
    token = get_or_create_hud_token()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), termux_hud.Handler)
    port = srv.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()

    try:
        print(f"[E2E 1/5] Live Pocket HUD started at {base_url}")

        # 1. Register Android, macOS 32B, and Humanoid nodes in M35 Hive
        api_call(base_url, "/api/v35/hive/register", token, {
            "node_id": "pocket_android",
            "role": "pocket_android",
            "endpoint": base_url,
            "capabilities": ["voice", "sensors"],
            "max_param_b": 3.0,
        })
        api_call(base_url, "/api/v35/hive/register", token, {
            "node_id": "macbook-m-series",
            "role": "macos_workstation",
            "endpoint": base_url,  # Loopback test endpoint
            "capabilities": ["heavy_compute", "code_generation", "32b_reasoning"],
            "max_param_b": 32.0,
        })
        api_call(base_url, "/api/v35/hive/register", token, {
            "node_id": "humanoid-unit-01",
            "role": "humanoid_body",
            "endpoint": base_url,
            "capabilities": ["actuation", "lidar"],
            "max_param_b": 3.0,
        })
        hive = api_call(base_url, "/api/v35/hive", token)
        assert len(hive["nodes"]) >= 3, f"Expected >=3 active hive nodes, got {hive}"
        print(f"[E2E 2/5] M35 Hive registered {len(hive['nodes'])} live nodes.")

        # 2. Stream M34 Spatial Presence frame (arrived home on humanoid)
        presence = api_call(base_url, "/api/v34/presence", token, {
            "host": "humanoid_body",
            "wifi_ssid": "HomeWiFi",
            "home_ssid": "HomeWiFi",
            "human_detected": True,
            "lidar_clear_m": 1.4,
        })
        assert presence["posture"] == "DOCKED_HOME_GREETING", f"Unexpected posture: {presence}"
        print(f"[E2E 3/5] M34 Spatial Presence shifted -> {presence['posture']} (greeting={presence['proactive_greeting']})")

        # 3. Test 1-Tap 32B Hive Offload proxy
        offload = api_call(base_url, "/api/v35/hive/offload", token, {
            "command": "hello world python",
            "mode": "ask",
            "model": "qwen2.5-coder:32b",
        })
        assert offload["status"] == "offloaded_ok", f"Offload failed: {offload}"
        print(f"[E2E 4/5] M35 32B Offload routed to '{offload['routed_to']}' -> status={offload['status']}")

        # 4. Transfer Embodiment Lease -> Humanoid -> ROS2 Watchdog -> Recall to Phone
        lease_bot = api_call(base_url, "/api/v31/handoff", token, {
            "target_host": "humanoid_body",
            "target_endpoint": base_url,
            "arm_actuators": True,
        })
        adapter = ROS2HumanoidSafetyAdapter()
        adapter.pulse_heartbeat()
        adapter.release_estop(proposal_approved=True, lease_armed=lease_bot["lease"]["safety_armed"])
        twist = adapter.build_ros2_twist_packet(0.4, 0.1, lease=lease_bot["lease"], proposal_approved=True)
        assert twist["allowed"] is True, f"ROS2 packet blocked unexpectedly: {twist}"

        lease_phone = api_call(base_url, "/api/v31/handoff", token, {
            "target_host": "pocket_android",
            "target_endpoint": base_url,
            "arm_actuators": False,
        })
        assert lease_phone["lease"]["active_host"] == "pocket_android"
        assert lease_phone["lease"]["safety_armed"] is False
        print("[E2E 5/5] M31 Phone -> Humanoid (ROS2 Watchdog OK) -> Phone recall verified.")

        print("\n🚀 END-TO-END ANDROID <-> MACBOOK <-> HUMANOID LOOP PASSED!")
        return 0
    finally:
        srv.shutdown()

if __name__ == "__main__":
    raise SystemExit(main())
