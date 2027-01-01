import os
import sqlite3
import tempfile
import time
import unittest
from core.hologram_telemetry import compute_live_auren_vector

class TestHologramTelemetry(unittest.TestCase):
    def test_computes_8_channel_vector_from_sqlite_stores(self):
        with tempfile.TemporaryDirectory() as tmp:
            with sqlite3.connect(os.path.join(tmp, "rag_index.db")) as c:
                c.execute("CREATE TABLE rag_chunks (id INTEGER PRIMARY KEY)")
                c.executemany("INSERT INTO rag_chunks DEFAULT VALUES", [() for _ in range(10)])

            with sqlite3.connect(os.path.join(tmp, "discoveries.db")) as c:
                c.execute("CREATE TABLE discovery_stream (id INTEGER PRIMARY KEY, novelty_score REAL)")
                c.execute("INSERT INTO discovery_stream (novelty_score) VALUES (0.90)")

            with sqlite3.connect(os.path.join(tmp, "watcher_state.db")) as c:
                c.execute("CREATE TABLE file_hashes (path TEXT PRIMARY KEY, updated_at REAL)")
                c.execute("INSERT INTO file_hashes VALUES ('a.py', ?)", (time.time(),))

            with sqlite3.connect(os.path.join(tmp, "m30_tasks.db")) as c:
                c.execute("CREATE TABLE m30_tasks (id INTEGER PRIMARY KEY, status TEXT)")
                c.execute("INSERT INTO m30_tasks (status) VALUES ('DONE')")

            vec = compute_live_auren_vector(home_dir=tmp)
            for key in ("AVL", "TPA", "P", "AA", "VP", "AP", "TA", "R"):
                self.assertIn(key, vec)
            self.assertEqual(vec["AVL"], 1.0)
            self.assertEqual(vec["VP"], 10)
            self.assertEqual(vec["AA"], 1)
            self.assertEqual(vec["AP"], 1)
            self.assertEqual(vec["TPA"], 2)
            self.assertEqual(vec["R"], 0.9)
            self.assertGreaterEqual(vec["TA"], 0.95)

if __name__ == "__main__":
    unittest.main(verbosity=2)
