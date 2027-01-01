import sqlite3

class AurenMemoryStore:
    def __init__(self, db_path: str, promotion_threshold: int = 3):
        self.db_path = db_path
        self.threshold = promotion_threshold
        with sqlite3.connect(self.db_path) as c:
            c.execute("CREATE TABLE IF NOT EXISTS goals (task_id TEXT PRIMARY KEY, hits INT, status TEXT)")

    def upsert_counter_goal(self, goal: dict) -> str:
        tid = goal["task_id"]
        with sqlite3.connect(self.db_path) as c:
            row = c.execute("SELECT hits FROM goals WHERE task_id=?", (tid,)).fetchone()
            hits = (row[0] + 1) if row else 1
            status = "QUEUED" if hits >= self.threshold else "PROPOSED"
            c.execute("INSERT OR REPLACE INTO goals VALUES (?, ?, ?)", (tid, hits, status))
        return f"{tid}: {status} (hits={hits})"
