import hashlib
import math
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple


@dataclass
class Pose2D:
    x: float
    y: float
    theta: float
    pitch_deg: float = 0.0
    roll_deg: float = 0.0


class PredictiveSpatialTwin:
    def __init__(self, geofence_radius_m: float = 2.5, max_tilt_deg: float = 20.0):
        self.geofence_radius_m = geofence_radius_m
        self.max_tilt_deg = max_tilt_deg
        self.obstacles: List[Tuple[float, float, float]] = []

    def add_obstacle(self, x: float, y: float, radius: float):
        self.obstacles.append((x, y, radius))

    def simulate_action(
        self, start: Pose2D, linear_v: float, angular_w: float, horizon_s: float = 2.0, dt: float = 0.1
    ) -> Tuple[bool, str, List[Pose2D]]:
        trajectory: List[Pose2D] = []
        curr = Pose2D(start.x, start.y, start.theta, start.pitch_deg, start.roll_deg)

        if abs(curr.pitch_deg) > self.max_tilt_deg or abs(curr.roll_deg) > self.max_tilt_deg:
            return False, "BLOCKED: Unsafe initial tilt", [curr]

        for _ in range(int(horizon_s / dt)):
            theta = curr.theta + angular_w * dt
            x = curr.x + linear_v * math.cos(theta) * dt
            y = curr.y + linear_v * math.sin(theta) * dt
            curr = Pose2D(x, y, theta, curr.pitch_deg, curr.roll_deg)
            trajectory.append(curr)

            if math.hypot(x, y) > self.geofence_radius_m:
                return False, f"BLOCKED: Exceeds {self.geofence_radius_m}m geofence", trajectory

            for ox, oy, orad in self.obstacles:
                if math.hypot(x - ox, y - oy) <= (orad + 0.15):
                    return False, f"BLOCKED: Obstacle collision at ({ox:.2f}, {oy:.2f})", trajectory

        return True, "SAFE: Verified in spatial twin", trajectory


class SleepConsolidator:
    def __init__(self, db_path: str = "~/.auren/persistent_self_model.db"):
        path = Path(db_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = str(path)
        self._init_schema()

    def _init_schema(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS episodic_buffer (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tag TEXT,
                    content TEXT,
                    salience REAL,
                    consolidated INTEGER DEFAULT 0,
                    created_at REAL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS semantic_rules (
                    rule_hash TEXT PRIMARY KEY,
                    tag TEXT,
                    summary TEXT,
                    support_count INTEGER DEFAULT 1,
                    updated_at REAL
                )
                """
            )

    def log_episode(self, tag: str, content: str, salience: float = 0.5):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO episodic_buffer (tag, content, salience, created_at) VALUES (?, ?, ?, ?)",
                (tag, content.strip(), salience, time.time()),
            )

    def consolidate(self, min_salience: float = 0.4) -> int:
        promoted = 0
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT id, tag, content, salience FROM episodic_buffer WHERE consolidated = 0"
            ).fetchall()
            for row_id, tag, content, salience in rows:
                if salience >= min_salience:
                    r_hash = hashlib.sha256(f"{tag}:{content.lower()}".encode()).hexdigest()[:16]
                    conn.execute(
                        """
                        INSERT INTO semantic_rules (rule_hash, tag, summary, support_count, updated_at)
                        VALUES (?, ?, ?, 1, ?)
                        ON CONFLICT(rule_hash) DO UPDATE SET
                            support_count = support_count + 1,
                            updated_at = excluded.updated_at
                        """,
                        (r_hash, tag, content, time.time()),
                    )
                    promoted += 1
                conn.execute("UPDATE episodic_buffer SET consolidated = 1 WHERE id = ?", (row_id,))
            conn.execute("DELETE FROM episodic_buffer WHERE consolidated = 1 AND salience < ?", (min_salience,))
        return promoted


if __name__ == "__main__":
    twin = PredictiveSpatialTwin()
    twin.add_obstacle(1.2, 0.0, 0.25)
    safe, msg, _ = twin.simulate_action(Pose2D(0.0, 0.0, 0.0), linear_v=0.8, angular_w=0.0)
    sc = SleepConsolidator("~/.auren/termux_m28_test.db")
    sc.log_episode("twin_guard", msg, salience=0.85)
    promoted = sc.consolidate()
    print(f"Twin Check: {safe} ({msg}) | Consolidated Rules: {promoted}")
