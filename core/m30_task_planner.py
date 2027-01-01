import json
import os
import sqlite3
import time
from typing import Any, Dict, List
from core.m28_bridge import list_recent_discoveries

class ManifestationTaskPlanner:
    """
    Promotes high-novelty Sephorious 'Manifestation' and 'Exposure' discovery events
    into persistent SQLite tasks (TODO -> IN_PROGRESS -> DONE) compatible with Auren's
    Active Task Board without modifying repository files automatically.
    """

    def __init__(self, task_db: str = "~/.auren/m30_tasks.db"):
        self.task_db = os.path.expanduser(task_db)
        os.makedirs(os.path.dirname(self.task_db), exist_ok=True)
        with sqlite3.connect(self.task_db) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS m30_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trace_id TEXT UNIQUE,
                    category TEXT NOT NULL,
                    title TEXT NOT NULL,
                    evidence_json TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'TODO',
                    created_at REAL NOT NULL
                )
            """)

    def sync_from_discoveries(self, limit: int = 20) -> Dict[str, Any]:
        events = list_recent_discoveries(limit=limit)
        queued = 0
        with sqlite3.connect(self.task_db) as conn:
            for ev in events:
                if ev["category"] not in ("Manifestation", "Exposure"):
                    continue
                exists = conn.execute(
                    "SELECT 1 FROM m30_tasks WHERE trace_id = ?", (ev["trace_id"],)
                ).fetchone()
                if exists:
                    continue
                conn.execute(
                    "INSERT INTO m30_tasks (trace_id, category, title, evidence_json, status, created_at) "
                    "VALUES (?, ?, ?, ?, 'TODO', ?)",
                    (
                        ev["trace_id"],
                        ev["category"],
                        ev["summary"],
                        json.dumps(ev["evidence"]),
                        time.time(),
                    ),
                )
                queued += 1
        return {"promoted_tasks": queued, "tasks": self.list_tasks()}

    def list_tasks(self, limit: int = 25) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.task_db) as conn:
            rows = conn.execute(
                "SELECT id, trace_id, category, title, evidence_json, status, created_at "
                "FROM m30_tasks ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            {
                "id": r[0],
                "trace_id": r[1],
                "category": r[2],
                "title": r[3],
                "evidence": json.loads(r[4]),
                "status": r[5],
                "created_at": r[6],
            }
            for r in rows
        ]


    def mark_done(self, task_id: int) -> Dict[str, Any]:
        with sqlite3.connect(self.task_db) as conn:
            conn.execute("UPDATE m30_tasks SET status = 'DONE' WHERE id = ?", (task_id,))
        return {"updated_id": task_id, "tasks": self.list_tasks()}
