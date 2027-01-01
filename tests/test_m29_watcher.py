import unittest
from unittest.mock import patch
from core.m29_autonomous_watcher import AutonomousDiscoveryWatcher

class TestM29AutonomousWatcher(unittest.TestCase):
    def test_detects_hash_drift_and_skips_unchanged(self):
        with patch("core.m29_autonomous_watcher.ingest_path_to_rag", return_value=2) as mock_ingest, \
             patch("core.m29_autonomous_watcher.run_discovery_query", return_value={"answer": "ok", "discoveries": []}):
            import tempfile, os
            with tempfile.TemporaryDirectory() as tmp:
                target_file = os.path.join(tmp, "sample.py")
                with open(target_file, "w", encoding="utf-8") as f:
                    f.write("x = 1\n")

                watcher = AutonomousDiscoveryWatcher(state_db=os.path.join(tmp, "state.db"))

                # First scan detects new file
                r1 = watcher.scan_and_synthesize([target_file])
                self.assertEqual(r1["changed_files"], [target_file])
                self.assertEqual(r1["reindexed_chunks"], 2)
                self.assertEqual(mock_ingest.call_count, 1)

                # Second scan with no edits detects 0 changes
                r2 = watcher.scan_and_synthesize([target_file])
                self.assertEqual(r2["changed_files"], [])
                self.assertEqual(r2["reindexed_chunks"], 0)

                # Modify file -> detects drift again
                with open(target_file, "w", encoding="utf-8") as f:
                    f.write("x = 2\n")
                r3 = watcher.scan_and_synthesize([target_file])
                self.assertEqual(r3["changed_files"], [target_file])

if __name__ == "__main__":
    unittest.main(verbosity=2)
