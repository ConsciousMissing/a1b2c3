import json
import os
import shutil
import sqlite3
import subprocess
import time
import urllib.request
from pathlib import Path
from typing import Dict, List

class LiveDialogueEngine:
    def __init__(self, db_path: str = "~/.auren/persistent_self_model.db"):
        path = Path(db_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = str(path)
        self.ollama_url = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
        self.preferred_model = os.getenv("LLM_MODEL", "llama3.2:1b")
        self.last_reply: str = "Online and sensing the 4D workspace. What are we building or exploring?"
        self.last_question: str = ""
        self.last_interaction_ts: float = time.time()
        self._init_schema()

    def _init_schema(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS dialogue_turns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT,
                    text TEXT,
                    arousal REAL,
                    created_at REAL
                )
                """
            )

    def _log_turn(self, role: str, text: str, arousal: float):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO dialogue_turns (role, text, arousal, created_at) VALUES (?, ?, ?, ?)",
                (role, text[:500], float(arousal), time.time()),
            )

    def recent_turns(self, limit: int = 6) -> List[Dict[str, str]]:
        try:
            with sqlite3.connect(self.db_path) as conn:
                rows = conn.execute(
                    "SELECT role, text FROM dialogue_turns ORDER BY id DESC LIMIT ?", (limit,)
                ).fetchall()
            return [{"role": r, "text": t} for r, t in reversed(rows)]
        except Exception:
            return []

    def _speak(self, text: str):
        if shutil.which("termux-tts-speak"):
            try:
                subprocess.Popen(
                    ["termux-tts-speak", text[:220]],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except Exception:
                pass

    def _call_ollama(self, prompt: str) -> str:
        payload = json.dumps({
            "model": self.preferred_model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.7, "num_predict": 140},
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{self.ollama_url}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data.get("response", "")).strip()

    def respond_to_user(self, user_text: str, telemetry: Dict[str, object], speak: bool = True) -> str:
        clean = user_text.strip()
        if not clean:
            return self.last_reply
        arousal = float(telemetry.get("arousal", 0.2))
        self.last_interaction_ts = time.time()
        self._log_turn("user", clean, arousal)

        history = "\n".join(f"{t['role'].upper()}: {t['text']}" for t in self.recent_turns(4))
        senses = telemetry.get("senses", {})
        sys_prompt = (
            "You are Auren, a real-time embodied AI assistant grounded in live sensor telemetry. "
            "Respond naturally, directly, and conversationally in 1-3 short sentences, and end with a concise, "
            "relevant follow-up question when helpful to keep dialogue interactive.\n"
            f"[LIVE REALITY] Arousal={arousal:.2f}, Pose=({telemetry.get('x', 0):.2f}m, {telemetry.get('y', 0):.2f}m), "
            f"Twin={telemetry.get('twin_status', 'SAFE')}, Color={senses.get('color', '#00e5ff')}, "
            f"Sound={senses.get('sound', 'quiet')}, Touch={senses.get('touch', 'none')}\n"
            f"{history}\nAUREN:"
        )
        try:
            reply = self._call_ollama(sys_prompt)
            if not reply:
                raise RuntimeError("empty_ollama")
        except Exception:
            # Immediate real-time local fallback when Ollama daemon isn't running
            reply = (
                f"I heard '{clean}' while sensing arousal at {arousal:.2f} and {telemetry.get('twin_status', 'SAFE')}. "
                "What would you like me to focus on or test next?"
            )

        self.last_reply = reply
        self._log_turn("auren", reply, arousal)
        if speak:
            self._speak(reply)
        return reply

    def maybe_ask_proactive_question(self, telemetry: Dict[str, object]) -> str:
        now = time.time()
        arousal = float(telemetry.get("arousal", 0.2))
        if now - self.last_interaction_ts < 18.0:
            return self.last_question
        self.last_interaction_ts = now
        if arousal > 0.55:
            q = f"I just felt a sensory spike (arousal {arousal:.2f})—did something move or change around us?"
        else:
            q = "Everything in the 2.5m geofence is calm. What task or question should we explore next?"
        self.last_question = q
        self._log_turn("auren_curiosity", q, arousal)
        return q
