import json
import unittest

from core.avatar_4d_engine import compute_4d_profile
from core.hud_m28_adapter import RUNTIME
from core.live_dialogue_engine import LiveDialogueEngine
from core.parliament_4d_bridge import evaluate_parliament_4d

class TestM28Unified4D(unittest.TestCase):
    def test_4d_profile_and_dialogue(self):
        p_calm = compute_4d_profile(0.2, False, True, "quiet", "#00bfa5")
        self.assertEqual(p_calm["primary_hex"], "#00e5ff")
        parl = evaluate_parliament_4d(0.75, "voice", "Align 4D hologram")
        self.assertIn("topology_4d", parl)
        dlg = LiveDialogueEngine("~/.auren/test_dialogue.db")
        reply = dlg.respond_to_user("How are you sensing the room?", {"arousal": 0.4, "twin_status": "SAFE"}, speak=False)
        self.assertTrue(len(reply) > 10)

    def test_adapter_endpoints_and_radar(self):
        code_html, _, body_html = RUNTIME.handle_http("/avatar-4d")
        self.assertEqual(code_html, 200)
        self.assertIn(b"AUREN // 4D PROJECTION", body_html)
        code_v, _, body_v = RUNTIME.handle_http("/api/m28/voice?text=Hello%20Auren&speak=0")
        self.assertEqual(code_v, 200)
        self.assertIn("reply", json.loads(body_v.decode()))
        code_st, _, body_st = RUNTIME.handle_http("/api/m28/state")
        self.assertIn("twin_path", json.loads(body_st.decode()))
        RUNTIME.ncc.stop()

if __name__ == "__main__":
    unittest.main()
