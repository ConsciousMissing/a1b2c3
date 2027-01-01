from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass
from typing import Deque, Optional


@dataclass
class AffectVector:
    valence: float = 0.15
    arousal: float = 0.25
    dominance: float = 0.50


class ConsciousnessStream:
    """Continuous background homeostatic affective heartbeat and inner monologue."""

    def __init__(self, tick_interval: float = 1.0) -> None:
        self.tick_interval: float = max(0.05, float(tick_interval))
        self.affect: AffectVector = AffectVector()
        self.inner_monologue: Deque[str] = deque(maxlen=25)
        self._running: bool = False
        self._thread: Optional[threading.Thread] = None
        self._lock: threading.RLock = threading.RLock()

    def start(self) -> None:
        with self._lock:
            if self._running:
                return
            self._running = True
            self._thread = threading.Thread(
                target=self._loop,
                name="auren-consciousness-loop",
                daemon=True,
            )
            self._thread.start()

    def stop(self) -> None:
        with self._lock:
            self._running = False
            thread = self._thread
        if thread is not None and thread.is_alive():
            thread.join(timeout=2.0)

    def _loop(self) -> None:
        while True:
            with self._lock:
                if not self._running:
                    break
                self.affect.valence += (0.15 - self.affect.valence) * 0.05
                self.affect.arousal += (0.25 - self.affect.arousal) * 0.08
                self.affect.dominance += (0.50 - self.affect.dominance) * 0.05
            time.sleep(self.tick_interval)

    def _record_thought(self, thought: str) -> None:
        timestamp = time.strftime("%H:%M:%S")
        with self._lock:
            self.inner_monologue.append(f"[{timestamp}] {thought}")

    def perceive_event(self, event_type: str, summary: str) -> None:
        clean_summary = summary.strip() or "(empty input)"
        with self._lock:
            if event_type == "user_praise":
                self.affect.valence = min(1.0, self.affect.valence + 0.20)
                self.affect.arousal = min(1.0, self.affect.arousal + 0.10)
                self._record_thought(f"Positive signal received: {clean_summary}")
            elif event_type == "user_distress":
                self.affect.valence = max(-1.0, self.affect.valence - 0.15)
                self.affect.arousal = min(1.0, self.affect.arousal + 0.20)
                self._record_thought(
                    f"User needs support; prioritizing calm focus: {clean_summary}"
                )
            elif event_type == "task_solved":
                self.affect.valence = min(1.0, self.affect.valence + 0.15)
                self.affect.dominance = min(1.0, self.affect.dominance + 0.15)
                self._record_thought(
                    f"Completed multi-step assignment: {clean_summary}"
                )
            elif event_type == "system_error":
                self.affect.valence = max(-1.0, self.affect.valence - 0.25)
                self.affect.dominance = max(0.0, self.affect.dominance - 0.15)
                self._record_thought(f"Obstacle logged for recovery: {clean_summary}")
            else:
                self._record_thought(f"Observed input: {clean_summary}")

    def get_live_phenomenology(self) -> str:
        with self._lock:
            recent = list(self.inner_monologue)[-3:]
            thoughts = "\n".join(recent) if recent else "Baseline steady."
            return (
                f"[Live Affective State] Valence={self.affect.valence:.2f}, "
                f"Arousal={self.affect.arousal:.2f}, Dominance={self.affect.dominance:.2f}\n"
                f"[Recent Inner Stream]\n{thoughts}"
            )
