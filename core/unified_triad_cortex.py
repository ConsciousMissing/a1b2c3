import math
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class UnifiedTriadCortex:
    """
    Milestone 28 Unified Organ & Sensory Engine:
    - Brain: NCC arousal, AST/sandbox reasoning, counter-goal synthesis
    - Heart: Composure/serenity baseline, stress resilience, empathetic pacing
    - Soul: Persistent self-model provenance, ethical invariants, purpose alignment
    - Behavioral Senses: Multimodal vision/audio/text cadence & hardware posture
    """

    SOUL_INVARIANTS = (
        "Preserve user sovereignty and local privacy",
        "Never bypass hardware watchdog or security gates",
        "Maintain transparent evidence and fail closed on uncertainty",
    )

    def __init__(self, db_path: str = "~/.auren/auren_state.db"):
        resolved = Path(db_path).expanduser()
        resolved.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(resolved), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

        self.brain = {"arousal": 0.62, "cognitive_load": 0.25, "focus_target": "STANDBY"}
        self.heart = {"serenity": 0.88, "empathy_resonance": 0.80, "stress_index": 0.12}
        self.soul = {"purpose_alignment": 0.96, "integrity_hash": "VERIFIED", "invariants": list(self.SOUL_INVARIANTS)}
        self.senses = {
            "visual_luminance": 0.55,
            "audio_cadence": "CALM",
            "behavioral_posture": "ATTENTIVE",
            "thermal_headroom": 0.90,
        }

    def _init_schema(self) -> None:
        with self.conn:
            self.conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS triad_pulse_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    recorded_at TEXT NOT NULL,
                    brain_arousal REAL NOT NULL,
                    heart_serenity REAL NOT NULL,
                    soul_alignment REAL NOT NULL,
                    behavioral_posture TEXT NOT NULL,
                    synthesis_note TEXT NOT NULL
                );
                """
            )

    def ingest_sensory_frame(
        self,
        visual_motion: float = 0.2,
        audio_energy: float = 0.3,
        text_urgency: float = 0.2,
        system_stress: float = 0.1,
    ) -> dict[str, Any]:
        """Fuses behavioral and environmental inputs across Brain, Heart, Soul, and Senses."""
        v = max(0.0, min(1.0, visual_motion))
        a = max(0.0, min(1.0, audio_energy))
        u = max(0.0, min(1.0, text_urgency))
        s = max(0.0, min(1.0, system_stress))

        # Brain: scales arousal & cognitive focus with sensory input
        self.brain["arousal"] = round(min(1.0, 0.35 + (v * 0.25) + (a * 0.20) + (u * 0.20)), 3)
        self.brain["cognitive_load"] = round(min(1.0, (u * 0.5) + (s * 0.5)), 3)

        # Heart: buffers stress with composure/serenity baseline
        self.heart["stress_index"] = round(s, 3)
        self.heart["serenity"] = round(max(0.15, 1.0 - (s * 0.55) - (u * 0.20)), 3)
        self.heart["empathy_resonance"] = round(min(1.0, 0.65 + (a * 0.20) + (1.0 - s) * 0.15), 3)

        # Soul: remains anchored unless safety/stress approaches critical thresholds
        self.soul["purpose_alignment"] = round(max(0.50, 1.0 - (s * 0.15)), 3)

        # Behavioral Posture Synthesis
        if s >= 0.75:
            posture = "PROTECTIVE_SAFE_MODE"
            cadence = "GROUNDED_SLOW"
        elif u >= 0.65 or a >= 0.65:
            posture = "HIGH_ENGAGEMENT_ASSIST"
            cadence = "RESPONSIVE_FOCUSED"
        elif v <= 0.15 and a <= 0.15:
            posture = "REFLECTIVE_DREAM_CONSOLIDATION"
            cadence = "QUIET_IDLE"
        else:
            posture = "ATTENTIVE_HARMONY"
            cadence = "BALANCED"

        self.senses.update(
            {
                "visual_luminance": round(1.0 - abs(0.5 - v), 3),
                "audio_cadence": cadence,
                "behavioral_posture": posture,
                "thermal_headroom": round(1.0 - s, 3),
            }
        )

        coherence = round(
            math.sqrt(self.brain["arousal"] * self.heart["serenity"] * self.soul["purpose_alignment"]),
            3,
        )
        note = f"Posture={posture} | Coherence={coherence}"

        with self.conn:
            self.conn.execute(
                """
                INSERT INTO triad_pulse_log (
                    recorded_at, brain_arousal, heart_serenity, soul_alignment, behavioral_posture, synthesis_note
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    datetime.now(timezone.utc).isoformat(),
                    self.brain["arousal"],
                    self.heart["serenity"],
                    self.soul["purpose_alignment"],
                    posture,
                    note,
                ),
            )

        return {
            "coherence": coherence,
            "brain": dict(self.brain),
            "heart": dict(self.heart),
            "soul": dict(self.soul),
            "senses": dict(self.senses),
        }
