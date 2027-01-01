import sqlite3
from datetime import datetime
from typing import List, Dict, Any

class AurenMemoryStore:
    def __init__(self, db_path: str = "auren_state.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_tables()

    def _init_tables(self) -> None:
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS counter_goals (
                    task_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    bottleneck_type TEXT NOT NULL,
                    proposed_solution TEXT NOT NULL,
                    acceptance_criteria TEXT NOT NULL,
                    occurrence_count INTEGER DEFAULT 1,
                    roi_score REAL DEFAULT 0.0,
                    status TEXT DEFAULT 'PROPOSED',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS learned_boundaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    module_name TEXT UNIQUE NOT NULL,
                    constraint_rule TEXT NOT NULL,
                    triggered_by_error TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def upsert_counter_goal(self, goal: Dict[str, Any]) -> str:
        now = datetime.utcnow().isoformat()
        existing = self.conn.execute(
            "SELECT task_id, occurrence_count FROM counter_goals WHERE title = ? AND status != 'MERGED'",
            (goal["title"],)
        ).fetchone()

        with self.conn:
            if existing:
                new_count = existing["occurrence_count"] + 1
                new_status = "QUEUED" if new_count >= 3 else "PROPOSED"
                self.conn.execute("""
                    UPDATE counter_goals
                    SET occurrence_count = ?, status = ?, updated_at = ?
                    WHERE task_id = ?
                """, (new_count, new_status, now, existing["task_id"]))
                return f"INCREMENTED ({new_count}x) -> {new_status}"

            self.conn.execute("""
                INSERT INTO counter_goals (
                    task_id, title, bottleneck_type, proposed_solution,
                    acceptance_criteria, roi_score, status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'PROPOSED', ?, ?)
            """, (
                goal["task_id"], goal["title"], goal["bottleneck_type"],
                goal["proposed_solution"], goal["acceptance_criteria"],
                goal.get("estimated_roi_score", 5.0), now, now
            ))
            return "CREATED -> PROPOSED"

    def record_boundary(self, module_name: str, rule: str, error_summary: str) -> None:
        now = datetime.utcnow().isoformat()
        with self.conn:
            self.conn.execute("""
                INSERT INTO learned_boundaries (module_name, constraint_rule, triggered_by_error, created_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(module_name) DO UPDATE SET
                    constraint_rule = excluded.constraint_rule,
                    triggered_by_error = excluded.triggered_by_error,
                    created_at = excluded.created_at
            """, (module_name, rule, error_summary[:200], now))

    def get_active_boundaries(self) -> List[Dict[str, str]]:
        rows = self.conn.execute("SELECT module_name, constraint_rule FROM learned_boundaries").fetchall()
        return [dict(row) for row in rows]
