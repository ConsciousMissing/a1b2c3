import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
import math
import shutil
import sqlite3
import struct
import subprocess
import time
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from core.active_workspace import WorkspaceSignal
from core.visual_delta import VisualDeltaObserver


class MultimodalSensorium:
    def __init__(self, db_path: str = "~/.auren/persistent_self_model.db"):
        path = Path(db_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = str(path)
        self.visual_obs = VisualDeltaObserver()
        self.last_touch: Dict[str, float] = {"x": 0.5, "y": 0.5, "pressure": 0.0, "ts": 0.0}
        self.last_voice_text: str = ""
        self.last_color_hex: str = "#00e5ff"
        self.last_sound_db: float = 0.0
        self._init_schema()

    def _init_schema(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sensory_timeline (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    modality TEXT,
                    intensity REAL,
                    detail TEXT,
                    created_at REAL
                )
                """
            )

    def record_sense(self, modality: str, intensity: float, detail: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO sensory_timeline (modality, intensity, detail, created_at) VALUES (?, ?, ?, ?)",
                (modality, float(intensity), detail[:240], time.time()),
            )

    def register_touch(self, x: float, y: float, pressure: float = 1.0):
        self.last_touch = {"x": x, "y": y, "pressure": pressure, "ts": time.time()}
        self.record_sense("touch", min(1.0, pressure), f"Touch at ({x:.2f}, {y:.2f}) p={pressure:.2f}")

    def register_voice(self, transcript: str, speak_ack: bool = False):
        self.last_voice_text = transcript.strip()
        self.record_sense("voice", 0.95, f"Heard: {self.last_voice_text}")
        if speak_ack and shutil.which("termux-tts-speak"):
            try:
                subprocess.Popen(
                    ["termux-tts-speak", f"Sensed: {self.last_voice_text[:60]}"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except Exception:
                pass

    def sample_sound(self) -> Tuple[float, str]:
        if not shutil.which("termux-microphone-record"):
            return 0.05, "SOUND_IDLE: mic tool unavailable"
        wav_path = Path("~/.auren/vision_cache/ambient.wav").expanduser()
        wav_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            subprocess.run(
                ["termux-microphone-record", "-f", str(wav_path), "-l", "1", "-e", "pcm_16bit", "-r", "8000", "-c", "1"],
                timeout=3,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            time.sleep(1.1)
            subprocess.run(["termux-microphone-record", "-q"], timeout=2, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if wav_path.exists() and wav_path.stat().st_size > 44:
                with wave.open(str(wav_path), "rb") as wf:
                    frames = wf.readframes(wf.getnframes())
                samples = struct.unpack(f"<{len(frames)//2}h", frames[: (len(frames) // 2) * 2])
                rms = math.sqrt(sum(s * s for s in samples) / max(1, len(samples))) / 32768.0
                self.last_sound_db = min(1.0, rms * 6.0)
                detail = f"SOUND_RMS={self.last_sound_db:.3f}"
                self.record_sense("sound", self.last_sound_db, detail)
                return self.last_sound_db, detail
        except Exception:
            pass
        return 0.05, "SOUND_QUIET"

    def extract_dominant_color(self) -> str:
        img_path = Path("~/.auren/vision_cache/latest_frame.jpg").expanduser()
        if img_path.exists() and img_path.stat().st_size > 128:
            raw = img_path.read_bytes()
            step = max(3, len(raw) // 96)
            r = sum(raw[i] for i in range(0, len(raw) - 2, step)) // max(1, len(raw) // step)
            g = sum(raw[i + 1] for i in range(0, len(raw) - 2, step)) // max(1, len(raw) // step)
            b = sum(raw[i + 2] for i in range(0, len(raw) - 2, step)) // max(1, len(raw) // step)
            self.last_color_hex = f"#{r:02x}{g:02x}{b:02x}"
        return self.last_color_hex

    def poll_all_signals(self, include_audio: bool = False) -> Tuple[List[WorkspaceSignal], Dict[str, str]]:
        vis_score, vis_status = self.visual_obs.capture_and_score()
        color_hex = self.extract_dominant_color()
        if vis_score > 0.06:
            self.record_sense("vision_color", vis_score, f"{vis_status} | color={color_hex}")

        sound_score = self.last_sound_db
        sound_status = f"SOUND_CACHED={sound_score:.2f}"
        if include_audio:
            sound_score, sound_status = self.sample_sound()

        touch_age = time.time() - self.last_touch["ts"]
        touch_active = 0.9 if touch_age < 2.0 else 0.05

        signals = [
            WorkspaceSignal("vision_color", f"{vis_status} ({color_hex})", 0.10, vis_score, precision=1.3),
            WorkspaceSignal("ambient_sound", sound_status, 0.10, sound_score, precision=1.2),
            WorkspaceSignal("tactile_touch", f"Touch ({self.last_touch['x']:.2f},{self.last_touch['y']:.2f})", 0.05, touch_active, precision=1.7),
        ]
        summary = {
            "vision": vis_status,
            "color": color_hex,
            "sound": sound_status,
            "touch": f"({self.last_touch['x']:.2f}, {self.last_touch['y']:.2f})",
            "voice": self.last_voice_text or "none",
        }
        return signals, summary


if __name__ == "__main__":
    ms = MultimodalSensorium("~/.auren/test_multimodal.db")
    ms.register_touch(0.42, 0.78, 0.9)
    ms.register_voice("System online", speak_ack=False)
    sigs, info = ms.poll_all_signals(include_audio=False)
    print("Multimodal Signals:", len(sigs), "| Summary:", info)
