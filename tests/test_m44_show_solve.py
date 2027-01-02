import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

import termux_hud
from core.hud_auth import get_or_create_hud_token
from core.m44_show_and_solve import ShowAndSolveBridge


class TestM44ShowAndSolve(unittest.TestCase):
    def test_blueprint_matching_and_socratic_checkpoint(self):
        bridge = ShowAndSolveBridge()
        res = bridge.analyze_frame(
            scene_description="Solar inverter showing low PV voltage fault",
            sensor_readings={"pv_volts": 14.2, "temp_c": 38.5},
            urgency=0.2,
            user_mastery=0.3,
        )
        self.assertTrue(res.allowed)
        self.assertEqual(res.domain, "energy_microgrid")
        self.assertEqual(res.mode, "socratic_mentor")
        self.assertTrue(any("Checkpoint:" in s for s in res.steps))

    def test_hud_show_solve_endpoint(self):
        tok = get_or_create_hud_token()
        headers = {"X-AUREN-Token": tok, "Content-Type": "application/json"}
        server = ThreadingHTTPServer(("127.0.0.1", 0), termux_hud.Handler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/v44/show-solve",
                data=json.dumps({
                    "scene_description": "Emergency water filtration turbidity check",
                    "sensor_readings": {"tds_ppm": 410.0},
                    "urgency": 0.85,
                }).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                body = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(body["domain"], "water_stewardship")
                self.assertEqual(body["mode"], "crisis_copilot")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
