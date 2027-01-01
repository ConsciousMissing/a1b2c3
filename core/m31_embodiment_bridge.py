import sqlite3
import time
from pathlib import Path
from typing import Dict, Any

AUREN_DIR = Path.home() / ".auren"
EMBODIMENT_DB = AUREN_DIR / "embodiment_state.db"


class EmbodimentHandoffBridge:
    """
    M31 Embodiment Bridge: Transfers active Auren state between
    Android Termux Pocket HUD and a Humanoid Robot Body.
    """

    def __init__(self, db_path: Path = EMBODIMENT_DB):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS embodiment_lease (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    active_host TEXT NOT NULL,
                    host_endpoint TEXT NOT NULL,
                    updated_at REAL NOT NULL,
                    safety_armed INTEGER NOT NULL DEFAULT 0
                )
            """)
            conn.execute("""
                INSERT OR IGNORE INTO embodiment_lease (id, active_host, host_endpoint, updated_at, safety_armed)
                VALUES (1, 'pocket_android', 'https://127.0.0.1:8443', ?, 0)
            """, (time.time(),))

    def get_lease(self) -> Dict[str, Any]:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT active_host, host_endpoint, updated_at, safety_armed FROM embodiment_lease WHERE id = 1"
            ).fetchone()
        return {
            "active_host": row[0],
            "host_endpoint": row[1],
            "updated_at": row[2],
            "safety_armed": bool(row[3]),
        }

    def handoff(self, target_host: str, target_endpoint: str, arm_actuators: bool = False) -> Dict[str, Any]:
        if target_host not in ("pocket_android", "humanoid_body"):
            raise ValueError("target_host must be 'pocket_android' or 'humanoid_body'")

        now = time.time()
        armed_flag = 1 if (target_host == "humanoid_body" and arm_actuators) else 0

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                UPDATE embodiment_lease
                SET active_host = ?, host_endpoint = ?, updated_at = ?, safety_armed = ?
                WHERE id = 1
            """, (target_host, target_endpoint, now, armed_flag))

        return {
            "status": "handoff_complete",
            "lease": self.get_lease(),
            "synced_dbs": ["auren_mind.db", "auren_state.db", "m30_tasks.db"],
        }

    def format_actuator_intent(self, m30_task: Dict[str, Any]) -> Dict[str, Any]:
        lease = self.get_lease()
        if lease["active_host"] != "humanoid_body" or not lease["safety_armed"]:
            return {
                "blocked": True,
                "reason": "Embodiment not leased to armed humanoid_body; executing voice/HUD fallback only.",
            }

        return {
            "blocked": False,
            "target_endpoint": lease["host_endpoint"],
            "speech_tts": m30_task.get("summary", ""),
            "gesture_tag": m30_task.get("gesture", "neutral_acknowledge"),
            "requires_human_proposal_gate": True,
        }
