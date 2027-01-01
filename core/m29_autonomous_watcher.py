import hashlib
import os
import sqlite3
import time
from typing import Any, Dict, List
from core.m28_bridge import ingest_path_to_rag, run_discovery_query

class AutonomousDiscoveryWatcher:
    def __init__(self, state_db: str = "~/.auren/watcher_state.db"):
        self.state_db = os.path.expanduser(state_db)
        os.makedirs(os.path.dirname(self.state_db), exist_ok=True)
        with sqlite3.connect(self.state_db) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS file_hashes "
                "(path TEXT PRIMARY KEY, sha256 TEXT NOT NULL, updated_at REAL NOT NULL)"
            )

    @staticmethod
    def _hash_file(fpath: str) -> str:
        h = hashlib.sha256()
        with open(fpath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

    def scan_and_synthesize(self, watch_dirs: List[str] = None) -> Dict[str, Any]:
        targets = watch_dirs or ["README.md", "core"]
        changed: List[str] = []
        with sqlite3.connect(self.state_db) as conn:
            for t in targets:
                files = [t] if os.path.isfile(t) else (
                    [os.path.join(r, fn) for r, _, fns in os.walk(t) for fn in fns if fn.endswith((".py", ".md"))]
                    if os.path.isdir(t) else []
                )
                for fp in files:
                    dg = self._hash_file(fp)
                    row = conn.execute("SELECT sha256 FROM file_hashes WHERE path = ?", (fp,)).fetchone()
                    if not row or row[0] != dg:
                        changed.append(fp)
                        conn.execute(
                            "INSERT OR REPLACE INTO file_hashes (path, sha256, updated_at) VALUES (?, ?, ?)",
                            (fp, dg, time.time()),
                        )
        chunks = 0
        for fp in changed:
            try:
                chunks += ingest_path_to_rag(fp)
            except Exception:
                pass
        q = f"audit changed modules: {', '.join(os.path.basename(f) for f in changed[:5])}" if changed else "audit UnifiedTriadCortex"
        return {"changed_files": changed, "reindexed_chunks": chunks, "synthesis": run_discovery_query(q)}
