import json
import tempfile
import unittest
from pathlib import Path
from core.m31_embodiment_bridge import EmbodimentHandoffBridge
import termux_hud


class TestM31EmbodimentBridge(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "embodiment_test.db"
        self.bridge = EmbodimentHandoffBridge(db_path=self.db_path)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_default_lease_is_pocket_android(self):
        lease = self.bridge.get_lease()
        self.assertEqual(lease["active_host"], "pocket_android")
        self.assertFalse(lease["safety_armed"])

    def test_handoff_to_bot_and_back(self):
        res_bot = self.bridge.handoff("humanoid_body", "https://100.64.0.12:8443", arm_actuators=True)
        self.assertEqual(res_bot["lease"]["active_host"], "humanoid_body")
        self.assertTrue(res_bot["lease"]["safety_armed"])

        intent = self.bridge.format_actuator_intent({"summary": "Wave hello", "gesture": "wave"})
        self.assertFalse(intent["blocked"])
        self.assertTrue(intent["requires_human_proposal_gate"])

        res_phone = self.bridge.handoff("pocket_android", "https://127.0.0.1:8443", arm_actuators=True)
        self.assertEqual(res_phone["lease"]["active_host"], "pocket_android")
        self.assertFalse(res_phone["lease"]["safety_armed"])

        blocked_intent = self.bridge.format_actuator_intent({"summary": "Wave hello"})
        self.assertTrue(blocked_intent["blocked"])

    def test_termux_hud_lease_get_route(self):
        res = termux_hud.handle_m28_http_get("/api/v31/lease")
        self.assertIsNotNone(res)
        code, ctype, raw = res
        self.assertEqual(code, 200)
        data = json.loads(raw.decode("utf-8"))
        self.assertIn("active_host", data)
        self.assertIn("safety_armed", data)


if __name__ == "__main__":
    unittest.main()
