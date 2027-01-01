"""Milestone 38: Third-Order ('Third-Eye') Recursive Meta-Observer."""
from __future__ import annotations

from collections import deque
from typing import Deque, Dict, List


class ThirdEyeMetaObserver:
    """Observes AUREN's own Global Workspace focus stream to detect fixation loops and drift."""

    def __init__(self, window_size: int = 8, fixation_threshold: float = 0.75) -> None:
        self.window_size = max(3, int(window_size))
        self.fixation_threshold = float(fixation_threshold)
        self.focus_history: Deque[str] = deque(maxlen=self.window_size)
        self.coherence_history: Deque[float] = deque(maxlen=self.window_size)

    def observe_workspace(self, focus_module: str, salience: float = 0.5) -> Dict[str, object]:
        mod = str(focus_module or "unknown").strip()
        sal = max(0.0, min(1.0, float(salience)))
        self.focus_history.append(mod)
        self.coherence_history.append(sal)

        n = len(self.focus_history)
        dominant_ratio = self.focus_history.count(mod) / max(1, n)
        mean_salience = round(sum(self.coherence_history) / max(1, n), 4)

        anomalies: List[str] = []
        if n >= 4 and dominant_ratio >= self.fixation_threshold:
            anomalies.append(f"cognitive_fixation:{mod}:{dominant_ratio:.2f}")
        if n >= 3 and mean_salience < 0.25:
            anomalies.append(f"low_workspace_salience:{mean_salience:.2f}")

        intervention = "none"
        if any(a.startswith("cognitive_fixation:") for a in anomalies):
            intervention = "inject_novelty_interrupt"
        elif any(a.startswith("low_workspace_salience:") for a in anomalies):
            intervention = "trigger_allostatic_rest_or_reorient"

        return {
            "observed_focus": mod,
            "window_count": n,
            "dominant_ratio": round(dominant_ratio, 4),
            "mean_salience": mean_salience,
            "anomalies": anomalies,
            "meta_intervention": intervention,
            "self_reflective_state": "alert_reorienting" if anomalies else "coherent_lucid",
        }
