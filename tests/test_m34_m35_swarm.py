import json
import tempfile
import unittest
from pathlib import Path
from core.m34_spatial_presence import EmbodiedPresenceEngine
from core.m35_hive_swarm import DistributedHiveOrchestrator
import termux_hud

class TestM34AndM35(unittest.TestCase):
    def test_spatial_presence_posture_shifts(self):
        with tempfile.TemporaryDirectory() as tmp:
            eng = EmbodiedPresenceEngine(db_path=Path(tmp) / "presence.db")

            # Pocketed in dark office -> silent mode
            s1 = eng.ingest_frame({"host": "pocket_android", "lux": 5.0, "accel_state": "pocketed", "gps_zone": "office"})
            self.assertEqual(s1["posture"], "SILENT_POCKET")
            self.assertFalse(s1["voice_allowed"])

            # Docked on humanoid at home with human present -> proactive greeting
            s2 = eng.ingest_frame({
                "host": "humanoid_body",
                "wifi_ssid": "MyHomeNet",
                "home_ssid": "MyHomeNet",
                "human_detected": True,
                "lidar_clear_m": 1.5,
            })
            self.assertEqual(s2["posture"], "DOCKED_HOME_GREETING")
            self.assertTrue(s2["voice_allowed"])
            self.assertTrue(s2["proactive_greeting"])

    def test_hive_swarm_routing(self):
        with tempfile.TemporaryDirectory() as tmp:
            hive = DistributedHiveOrchestrator(db_path=Path(tmp) / "hive.db")
            hive.register_node("mac-studio", "macos_workstation", "https://100.64.0.10:8443", ["heavy_compute"], max_param_b=32.0, now=1000.0)
            hive.register_node("unitree-g1", "humanoid_body", "https://100.64.0.12:8443", ["actuation"], max_param_b=3.0, now=1000.0)

            r_code = hive.route_task("code_generation", now=1005.0)
            self.assertEqual(r_code["target_node"], "mac-studio")
            self.assertTrue(r_code["offloaded"])

            r_move = hive.route_task("motor_gesture", now=1005.0)
            self.assertEqual(r_move["target_node"], "unitree-g1")
            self.assertEqual(r_move["safety_gate"], "local_proposal_gate_and_watchdog_required")

            r_local = hive.route_task("voice_chat", now=1005.0)
            self.assertEqual(r_local["target_node"], "local_edge")
            self.assertFalse(r_local["offloaded"])

    def test_termux_hud_m34_m35_routes(self):
        r1 = termux_hud.handle_m28_http_get("/api/v34/presence")
        self.assertIsNotNone(r1)
        self.assertEqual(r1[0], 200)

        r2 = termux_hud.handle_m28_http_get("/api/v35/hive")
        self.assertIsNotNone(r2)
        self.assertIn("nodes", json.loads(r2[2].decode("utf-8")))


    def test_hive_32b_offload_fallback_when_mac_offline(self):
        res = termux_hud.execute_hive_32b_offload("write a python hello world function")
        self.assertIn(res["status"], ("local_only", "offload_fallback_local", "offloaded_ok"))
        self.assertIn("output", res)

if __name__ == "__main__":
    unittest.main()
