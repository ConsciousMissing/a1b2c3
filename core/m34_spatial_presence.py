import json
import sqlite3
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Any, Optional

AUREN_DIR = Path.home() / ".auren"
PRESENCE_DB = AUREN_DIR / "spatial_presence.db"

@dataclass
class SpatialContextFrame:
    host: str = "pocket_android"
    wifi_ssid: str = ""
    home_ssid: str = "HomeWiFi"
    lux: float = 120.0
    accel_state: str = "stationary"   # stationary | walking | pocketed | docked
    gps_zone: str = "unknown"         # home | office | transit | outdoor
    lidar_clear_m: float = 2.0
    human_detected: bool = False
    timestamp: float = 0.0

class EmbodiedPresenceEngine:
    """
    M34 Multimodal Spatial & Proprioceptive Awareness:
    Fuses Android phone sensors + robot vision/LiDAR into a deterministic
    interaction posture without unverified subjective claims.
    """

    def __init__(self, db_path: Path = PRESENCE_DB):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS presence_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    posture TEXT NOT NULL,
                    voice_allowed INTEGER NOT NULL,
                    proactive_greeting INTEGER NOT NULL,
                    frame_json TEXT NOT NULL,
                    updated_at REAL NOT NULL
                )
            """)
            default_frame = json.dumps(asdict(SpatialContextFrame(timestamp=time.time())))
            conn.execute("""
                INSERT OR IGNORE INTO presence_state
                (id, posture, voice_allowed, proactive_greeting, frame_json, updated_at)
                VALUES (1, 'MOBILE_VOICE', 1, 0, ?, ?)
            """, (default_frame, time.time()))

    def classify_posture(self, frame: SpatialContextFrame) -> Dict[str, Any]:
        at_home = (
            (frame.wifi_ssid and frame.wifi_ssid == frame.home_ssid)
            or frame.gps_zone == "home"
        )
        in_meeting_or_pocket = (
            frame.gps_zone == "office"
            or (frame.accel_state == "pocketed" and frame.lux < 15.0)
        )

        if frame.host == "humanoid_body" and at_home:
            posture = "DOCKED_HOME_GREETING"
            voice_allowed = True
            proactive_greeting = bool(frame.human_detected and frame.lidar_clear_m >= 0.8)
        elif in_meeting_or_pocket:
            posture = "SILENT_POCKET"
            voice_allowed = False
            proactive_greeting = False
        elif frame.host == "humanoid_body":
            posture = "PATROL_AWARE"
            voice_allowed = True
            proactive_greeting = False
        else:
            posture = "MOBILE_VOICE"
            voice_allowed = True
            proactive_greeting = False

        return {
            "posture": posture,
            "voice_allowed": voice_allowed,
            "proactive_greeting": proactive_greeting,
            "at_home": bool(at_home),
        }

    def ingest_frame(self, raw: Dict[str, Any], bus: Optional[Any] = None) -> Dict[str, Any]:
        now = time.time()
        frame = SpatialContextFrame(
            host=str(raw.get("host", "pocket_android")),
            wifi_ssid=str(raw.get("wifi_ssid", "")),
            home_ssid=str(raw.get("home_ssid", "HomeWiFi")),
            lux=float(raw.get("lux", 120.0)),
            accel_state=str(raw.get("accel_state", "stationary")),
            gps_zone=str(raw.get("gps_zone", "unknown")),
            lidar_clear_m=float(raw.get("lidar_clear_m", 2.0)),
            human_detected=bool(raw.get("human_detected", False)),
            timestamp=now,
        )
        decision = self.classify_posture(frame)
        payload = {
            **decision,
            "frame": asdict(frame),
            "updated_at": now,
        }
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                UPDATE presence_state
                SET posture = ?, voice_allowed = ?, proactive_greeting = ?, frame_json = ?, updated_at = ?
                WHERE id = 1
            """, (
                decision["posture"],
                int(decision["voice_allowed"]),
                int(decision["proactive_greeting"]),
                json.dumps(asdict(frame)),
                now,
            ))

        if bus is not None and hasattr(bus, "publish"):
            bus.publish("spatial.presence", "m34_presence", payload)

        return payload

    def get_state(self) -> Dict[str, Any]:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT posture, voice_allowed, proactive_greeting, frame_json, updated_at FROM presence_state WHERE id = 1"
            ).fetchone()
        return {
            "posture": row[0],
            "voice_allowed": bool(row[1]),
            "proactive_greeting": bool(row[2]),
            "frame": json.loads(row[3]),
            "updated_at": row[4],
        }
