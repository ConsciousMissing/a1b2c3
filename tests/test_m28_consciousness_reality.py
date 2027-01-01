import time
import unittest
from pathlib import Path

from core.active_workspace import ActiveInferenceWorkspace, NCCBridge, WorkspaceSignal
from core.multimodal_senses import MultimodalSensorium
from core.reality_engine import Pose2D, PredictiveSpatialTwin, SleepConsolidator


class TestM28Architecture(unittest.TestCase):
    def test_cpp_ncc_continuous_tick_and_estop(self):
        ncc = NCCBridge("core/libauren_ncc.so", hz=50.0)
        ncc.start()
        ncc.ingest(vx=0.5, omega=0.0, pitch=2.0, roll=0.0, estop=False)
        time.sleep(0.08)
        st = ncc.snapshot()
        self.assertGreaterEqual(st.tick_count, 2)
        self.assertFalse(st.estop_active)

        ncc.ingest(vx=0.5, omega=0.0, pitch=30.0, roll=0.0, estop=False)
        st_safe = ncc.snapshot()
        self.assertTrue(st_safe.estop_active)
        self.assertEqual(st_safe.vx, 0.0)
        ncc.stop()

    def test_active_inference_surprise_gating(self):
        ws = ActiveInferenceWorkspace(surprise_threshold=0.05)
        self.assertIsNone(ws.broadcast([WorkspaceSignal("routine", "idle", 0.2, 0.21, precision=1.0)]))
        loud = ws.broadcast([WorkspaceSignal("anomaly", "spike", 0.2, 0.95, precision=1.5)])
        self.assertIsNotNone(loud)
        self.assertEqual(loud.source, "anomaly")

    def test_predictive_twin_geofence_block(self):
        twin = PredictiveSpatialTwin(geofence_radius_m=2.5)
        safe, msg, _ = twin.simulate_action(Pose2D(2.2, 0.0, 0.0), linear_v=1.0, angular_w=0.0, horizon_s=1.0)
        self.assertFalse(safe)
        self.assertIn("geofence", msg)

    def test_multimodal_sensorium_and_sleep_consolidation(self):
        db = Path("~/.auren/test_m28_unit.db").expanduser()
        if db.exists():
            db.unlink()
        ms = MultimodalSensorium(str(db))
        ms.register_touch(0.3, 0.7, 0.85)
        ms.register_voice("Test voice memory", speak_ack=False)
        sigs, summary = ms.poll_all_signals(include_audio=False)
        self.assertEqual(len(sigs), 3)
        self.assertEqual(summary["voice"], "Test voice memory")

        sc = SleepConsolidator(str(db))
        sc.log_episode("rule", "Always verify twin before actuation", salience=0.9)
        self.assertEqual(sc.consolidate(min_salience=0.4), 1)
        if db.exists():
            db.unlink()


if __name__ == "__main__":
    unittest.main()
