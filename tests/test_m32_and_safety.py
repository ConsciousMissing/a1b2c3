import sqlite3
import tempfile
import unittest
from pathlib import Path
from core.m31_ros2_safety_adapter import ROS2HumanoidSafetyAdapter, MAX_LINEAR_VEL_MPS
from core.m32_memory_consolidator import MemoryConsolidator

class TestM31SafetyAndM32Consolidator(unittest.TestCase):
    def test_watchdog_estop_and_kinematic_clamping(self):
        adapter = ROS2HumanoidSafetyAdapter()
        lease = {"active_host": "humanoid_body", "safety_armed": True}

        # Stale heartbeat must block motion
        adapter.pulse_heartbeat(now=100.0)
        res_rel = adapter.release_estop(proposal_approved=True, lease_armed=True, now=100.1)
        self.assertFalse(res_rel["estop_latched"])

        # Safe command gets clamped to MAX_LINEAR_VEL_MPS
        pkt = adapter.build_ros2_twist_packet(5.0, 0.2, lease=lease, proposal_approved=True, now=100.2)
        self.assertTrue(pkt["allowed"])
        self.assertEqual(pkt["twist"]["linear"]["x"], MAX_LINEAR_VEL_MPS)

        # >500ms timeout auto-latches E-Stop
        stale_pkt = adapter.build_ros2_twist_packet(0.3, 0.0, lease=lease, proposal_approved=True, now=101.0)
        self.assertFalse(stale_pkt["allowed"])
        self.assertTrue(stale_pkt["estop_latched"])

    def test_memory_consolidator_prunes_duplicates_and_noise(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            db = base / "discoveries.db"
            with sqlite3.connect(db) as conn:
                conn.execute("CREATE TABLE discoveries (category TEXT, summary TEXT, novelty_score REAL)")
                conn.execute("INSERT INTO discoveries VALUES ('Insight', 'Signal A', 0.85)")
                conn.execute("INSERT INTO discoveries VALUES ('Insight', 'Signal A', 0.85)")
                conn.execute("INSERT INTO discoveries VALUES ('Discovery', 'Noise B', 0.10)")

            report = MemoryConsolidator(base_dir=base).consolidate(min_novelty=0.25)
            self.assertEqual(report["pruned_duplicates"], 1)
            self.assertEqual(report["pruned_low_novelty"], 1)

            with sqlite3.connect(db) as conn:
                rows = conn.execute("SELECT summary FROM discoveries").fetchall()
            self.assertEqual(rows, [("Signal A",)])

if __name__ == "__main__":
    unittest.main()
