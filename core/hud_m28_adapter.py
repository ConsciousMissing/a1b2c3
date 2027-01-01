import json
import math
import shutil
import sqlite3
import subprocess
import threading
import time
from pathlib import Path
from typing import Dict, Optional, Tuple
from urllib.parse import parse_qs, urlparse

from core.active_workspace import ActiveInferenceWorkspace, NCCBridge, WorkspaceSignal
from core.avatar_4d_engine import compute_4d_profile
from core.live_dialogue_engine import LiveDialogueEngine
from core.multimodal_senses import MultimodalSensorium
from core.parliament_4d_bridge import evaluate_parliament_4d
from core.reality_engine import Pose2D, PredictiveSpatialTwin, SleepConsolidator

ROOT = Path(__file__).resolve().parents[1]
HTML_FILE = ROOT / "static/avatar_4d.html"

class UnifiedM28Runtime:
    def __init__(self):
        self.ncc = NCCBridge(str(ROOT / "core/libauren_ncc.so"), hz=20.0)
        self.ws = ActiveInferenceWorkspace(surprise_threshold=0.015)
        self.twin = PredictiveSpatialTwin(geofence_radius_m=2.5, max_tilt_deg=35.0)
        self.sleep_db = SleepConsolidator("~/.auren/persistent_self_model.db")
        self.sensorium = MultimodalSensorium("~/.auren/persistent_self_model.db")
        self.dialogue = LiveDialogueEngine("~/.auren/persistent_self_model.db")
        self._started = False
        self.state: Dict[str, object] = {
            "winner": "quiet",
            "twin_status": "SAFE",
            "twin_safe": True,
            "twin_path": [],
            "cycles": 0,
            "rules": 0,
            "senses": {},
            "timeline": [],
            "dialogue": [],
            "auren_reply": self.dialogue.last_reply,
            "proactive_question": "",
            "profile": {},
            "parliament": {},
        }

    def ensure_started(self):
        if self._started:
            return
        self._started = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _read_imu(self) -> Tuple[float, float, float, float]:
        if not shutil.which("termux-sensor"):
            return 0.0, 0.0, 0.0, 0.0
        try:
            out = subprocess.check_output(["termux-sensor", "-s", "accelerometer,gyroscope", "-n", "1"], timeout=2)
            data = json.loads(out.decode())
            acc, gyr = [0.0, 0.0, 9.81], [0.0, 0.0, 0.0]
            for k, v in data.items():
                vals = v.get("values", [])
                if "accel" in k.lower() and len(vals) >= 3:
                    acc = vals[:3]
                elif "gyro" in k.lower() and len(vals) >= 3:
                    gyr = vals[:3]
            ax, ay, az = acc
            pitch = math.degrees(math.atan2(ax, math.hypot(ay, az)))
            roll = math.degrees(math.atan2(ay, math.hypot(ax, az)))
            return abs(math.hypot(ax, ay, az) - 9.81), gyr[2], pitch, roll
        except Exception:
            return 0.0, 0.0, 0.0, 0.0

    def _recent_timeline(self, limit: int = 5) -> list:
        try:
            with sqlite3.connect(self.sensorium.db_path) as conn:
                rows = conn.execute(
                    "SELECT modality, intensity, detail FROM sensory_timeline ORDER BY id DESC LIMIT ?", (limit,)
                ).fetchall()
            return [{"modality": m, "intensity": round(i, 2), "detail": d} for m, i, d in rows]
        except Exception:
            return []

    def _loop(self):
        self.ncc.start()
        while True:
            self.state["cycles"] = int(self.state["cycles"]) + 1
            vx, omega, pitch, roll = self._read_imu()
            self.ncc.ingest(vx=vx, omega=omega, pitch=pitch, roll=roll, estop=False)
            st = self.ncc.snapshot()

            sigs, s_info = self.sensorium.poll_all_signals(include_audio=(int(self.state["cycles"]) % 12 == 0))
            win = self.ws.broadcast([WorkspaceSignal("physical_imu", "Live IMU", 0.15, st.arousal, precision=1.5), *sigs])
            pose = Pose2D(st.x, st.y, st.theta, st.pitch_deg, st.roll_deg)
            safe, reason, traj = self.twin.simulate_action(pose, st.vx, st.omega, horizon_s=2.0, dt=0.2)

            win_src = win.source if win else "quiet"
            if win:
                self.state["winner"] = f"{win.source}: {win.content}"
                self.sleep_db.log_episode("avatar_4d", str(self.state["winner"]), salience=min(1.0, st.arousal + 0.35))
            else:
                self.state["winner"] = "quiet (4D baseline)"

            parl = evaluate_parliament_4d(st.arousal, win_src, s_info.get("voice", ""))
            prof = compute_4d_profile(st.arousal, st.estop_active, safe, win_src, s_info.get("color", "#00bfa5"))
            prof["intent_label"] = f"{prof['intent_label']} | {parl['topology_4d']}"

            self.state["twin_safe"] = safe
            self.state["twin_status"] = reason
            self.state["twin_path"] = [{"x": round(p.x, 3), "y": round(p.y, 3)} for p in traj]
            self.state["senses"] = s_info
            self.state["timeline"] = self._recent_timeline(5)
            self.state["parliament"] = parl
            self.state["profile"] = prof

            q = self.dialogue.maybe_ask_proactive_question({
                "arousal": st.arousal, "x": st.x, "y": st.y, "twin_status": reason, "senses": s_info
            })
            self.state["proactive_question"] = q
            self.state["dialogue"] = self.dialogue.recent_turns(6)

            if int(self.state["cycles"]) % 15 == 0 and st.arousal < 0.30:
                self.state["rules"] = int(self.state["rules"]) + self.sleep_db.consolidate()
            time.sleep(0.30)

    def handle_http(self, raw_path: str) -> Optional[Tuple[int, str, bytes]]:
        self.ensure_started()
        parsed = urlparse(raw_path)
        qs = parse_qs(parsed.query)

        if parsed.path == "/api/m28/touch":
            x, y, p = float(qs.get("x", [0.5])[0]), float(qs.get("y", [0.5])[0]), float(qs.get("p", [0.85])[0])
            self.sensorium.register_touch(x, y, p)
            self.ncc.ingest(0.35 * p, (x - 0.5) * 0.6, (y - 0.5) * 12.0, (x - 0.5) * 12.0, False)
            return 200, "application/json", b'{"ok":true}'

        if parsed.path == "/api/m28/voice":
            txt = qs.get("text", [""])[0]
            speak = qs.get("speak", ["1"])[0] != "0"
            self.sensorium.register_voice(txt, speak_ack=False)
            self.ncc.ingest(0.7, 0.15, 2.5, 0.0, False)
            st = self.ncc.snapshot()
            reply = self.dialogue.respond_to_user(
                txt,
                {"arousal": st.arousal, "x": st.x, "y": st.y, "twin_status": self.state["twin_status"], "senses": self.state["senses"]},
                speak=speak,
            )
            self.state["auren_reply"] = reply
            self.state["dialogue"] = self.dialogue.recent_turns(6)
            return 200, "application/json", json.dumps({"ok": True, "reply": reply}).encode()

        if parsed.path == "/api/m28/ingest":
            mode = qs.get("mode", ["PULSE"])[0]
            if mode == "ESTOP":
                self.ncc.ingest(0.0, 0.0, 32.0, 0.0, False)
            elif mode == "MOVE":
                self.ncc.ingest(0.55, 0.35, 1.5, -1.0, False)
            else:
                self.ncc.ingest(1.1, 0.25, 3.0, 0.0, False)
            return 200, "application/json", b'{"ok":true}'

        if parsed.path == "/api/m28/state":
            st = self.ncc.snapshot()
            payload = {
                "x": st.x, "y": st.y, "theta": st.theta,
                "pitch_deg": st.pitch_deg, "roll_deg": st.roll_deg,
                "arousal": st.arousal, "estop_active": st.estop_active,
                "tick_count": st.tick_count, **self.state,
            }
            return 200, "application/json", json.dumps(payload).encode()

        if parsed.path in ("/avatar-4d", "/4d"):
            return 200, "text/html; charset=utf-8", HTML_FILE.read_bytes()

        return None

RUNTIME = UnifiedM28Runtime()
