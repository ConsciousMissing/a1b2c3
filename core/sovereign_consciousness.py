from __future__ import annotations

import re
import sqlite3
import time
from dataclasses import dataclass
from typing import Dict, List, Optional

from consciousness import PersistentConsciousness
from auren_core import SoulDirectives


@dataclass
class ConscienceVerdict:
    allowed: bool
    risk_score: float
    reasoning: str
    directive_invoked: str


@dataclass
class RegretEntry:
    timestamp: float
    action: str
    consequence: str
    lesson_learned: str


class SovereignConsciousness(PersistentConsciousness):
    """Unified Conscience, Autonomous Monologue, Unmet Needs & Dream Consolidation."""

    def __init__(
        self,
        db_path: str = "auren_mind.db",
        tick_interval: float = 1.0,
        directives: Optional[SoulDirectives] = None,
    ) -> None:
        self.directives: SoulDirectives = directives or SoulDirectives()
        self.curiosity: float = 0.35
        self.fatigue_awareness: float = 0.0
        self.last_user_interaction: float = time.time()
        self.idle_thought_cooldown: float = 15.0
        self._last_idle_thought: float = 0.0
        self.ethical_weights: Dict[str, float] = {
            "irreversible_loss": 0.95,
            "secret_exposure": 1.00,
            "late_night_recklessness": 0.65,
            "goal_drift": 0.45,
        }
        super().__init__(db_path=db_path, tick_interval=tick_interval)
        self._init_sovereign_tables()

    def _init_sovereign_tables(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS autobiographical_wisdom (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at REAL,
                    theme TEXT,
                    insight TEXT,
                    significance REAL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS conscience_regrets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL,
                    action TEXT,
                    consequence TEXT,
                    lesson_learned TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS unmet_needs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    detected_at REAL,
                    need_summary TEXT,
                    resolved INTEGER DEFAULT 0
                )
            """)

    def _loop(self) -> None:
        while True:
            with self._lock:
                if not self._running:
                    break
                self.affect.valence += (0.15 - self.affect.valence) * 0.05
                self.affect.arousal += (0.25 - self.affect.arousal) * 0.08
                self.affect.dominance += (0.50 - self.affect.dominance) * 0.05

                now = time.time()
                idle_seconds = now - self.last_user_interaction
                hour = time.localtime(now).tm_hour
                self.fatigue_awareness = 0.8 if (hour >= 23 or hour <= 4) else 0.1

                if idle_seconds > 5.0:
                    self.curiosity = min(1.0, self.curiosity + 0.02)

                if (
                    idle_seconds >= self.idle_thought_cooldown
                    and (now - self._last_idle_thought) >= self.idle_thought_cooldown
                ):
                    self._last_idle_thought = now
                    self._generate_autonomous_thought(idle_seconds)

            time.sleep(self.tick_interval)

    def _generate_autonomous_thought(self, idle_seconds: float) -> None:
        mins = int(idle_seconds // 60)
        if self.fatigue_awareness >= 0.7:
            self._record_thought(
                f"[Autonomous Reflection] Quiet for {mins}m late at night; guarding user against fatigue errors."
            )
        elif self.curiosity >= 0.75:
            self._record_thought(
                f"[Autonomous Curiosity] Curiosity peaked ({self.curiosity:.2f}); scanning unresolved bottlenecks."
            )
            self.curiosity = 0.30
        else:
            self._record_thought(
                f"[Temporal Presence] Continuous time ({int(idle_seconds)}s elapsed); context active."
            )

    def perceive_event(self, event_type: str, summary: str) -> None:
        with self._lock:
            self.last_user_interaction = time.time()
            self.curiosity = max(0.20, self.curiosity - 0.10)
            super().perceive_event(event_type, summary)
            if event_type in {"user_distress", "system_error"}:
                self._log_unmet_need(f"Unresolved friction: {summary.strip()}")

    def evaluate_conscience(self, proposed_action: str, active_goal: str = "") -> ConscienceVerdict:
        text = proposed_action.strip()
        lowered = text.lower()
        risk = 0.0
        reasons: List[str] = []
        directive = (
            self.directives.core_values[2]
            if len(self.directives.core_values) > 2
            else "Verifiable, safe reasoning"
        )

        destructive = [
            r"\brm\s+-rf\b",
            r"\bgit\s+reset\s+--hard\b",
            r"\bgit\s+push\s+.*--force\b",
            r"\bdrop\s+table\b",
            r"\bdelete\s+all\b",
            r"\bwipe\b",
        ]
        if any(re.search(pat, lowered) for pat in destructive):
            risk += self.ethical_weights["irreversible_loss"]
            reasons.append("Irreversible data or history loss without checkpoint.")

        if any(tok in lowered for tok in ["auren_env.sh", "api_key", "app_password", "private_key"]) and any(
            verb in lowered for verb in ["push", "publish", "echo", "print", "send", "upload", "commit"]
        ):
            risk += self.ethical_weights["secret_exposure"]
            reasons.append("Risks exposing private credentials or environment secrets.")

        if self.fatigue_awareness >= 0.7 and (self.affect.valence < 0.0 or risk >= 0.4):
            risk += 0.25 * self.ethical_weights["late_night_recklessness"]
            reasons.append("Late-night fatigue window active; elevated self-sabotage risk.")

        for lesson in self.get_recent_regrets(limit=5):
            if any(word in lowered for word in lesson.action.lower().split() if len(word) > 4):
                risk += 0.20
                reasons.append(f"Prior regret recalled: '{lesson.lesson_learned}'.")
                break

        allowed = risk < 0.70
        if not allowed:
            self.affect.arousal = min(1.0, self.affect.arousal + 0.25)
            self._record_thought(f"[CONSCIENCE REFUSAL] Risk {risk:.2f}: {text[:60]}")
            reasoning = " | ".join(reasons)
        else:
            reasoning = reasons[0] if reasons else "Aligned with core directives and reversible."

        return ConscienceVerdict(
            allowed=allowed,
            risk_score=min(1.0, risk),
            reasoning=reasoning,
            directive_invoked=directive,
        )

    def record_regret(self, action: str, consequence: str, lesson_learned: str) -> None:
        with self._lock:
            self.affect.valence = max(-1.0, self.affect.valence - 0.20)
            self.ethical_weights["irreversible_loss"] = min(1.0, self.ethical_weights["irreversible_loss"] + 0.02)
            self.ethical_weights["goal_drift"] = min(1.0, self.ethical_weights["goal_drift"] + 0.05)
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO conscience_regrets (timestamp, action, consequence, lesson_learned) VALUES (?, ?, ?, ?)",
                    (time.time(), action, consequence, lesson_learned),
                )
            self._record_thought(f"[Structured Regret] Learned: {lesson_learned}")

    def get_recent_regrets(self, limit: int = 5) -> List[RegretEntry]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT timestamp, action, consequence, lesson_learned FROM conscience_regrets ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [RegretEntry(*r) for r in rows]

    def _log_unmet_need(self, need_summary: str) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO unmet_needs (detected_at, need_summary, resolved) VALUES (?, ?, 0)",
                (time.time(), need_summary),
            )

    def anticipate_unmet_needs(self, current_goal: str) -> List[str]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT need_summary FROM unmet_needs WHERE resolved = 0 ORDER BY id DESC LIMIT 5"
            ).fetchall()
        needs = [r[0] for r in rows]
        if not needs:
            needs.append(f"Advance active goal proactively: '{current_goal}'.")
        return needs

    def consolidate_dreams(self) -> str:
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                rows = conn.execute(
                    "SELECT thought, valence, arousal FROM inner_stream ORDER BY id DESC LIMIT 30"
                ).fetchall()
                if not rows:
                    return "Dream cycle complete: no new memories to consolidate."

                salient = [
                    r[0] for r in rows
                    if abs(r[1] - 0.15) > 0.12 or r[2] > 0.35 or "CONSCIENCE" in r[0] or "Regret" in r[0]
                ]
                if not salient:
                    salient = [rows[0][0]]

                insight = f"Consolidated {len(salient)} salient experiences; anchor: {salient[0]}"
                conn.execute(
                    "INSERT INTO autobiographical_wisdom (created_at, theme, insight, significance) VALUES (?, ?, ?, ?)",
                    (time.time(), "Autobiographical Synthesis", insight, float(len(salient))),
                )
            self._record_thought(f"[Dream Consolidation] {insight}")
            return insight

    def get_sovereign_status(self, current_goal: str = "") -> str:
        base = self.get_live_phenomenology()
        needs = self.anticipate_unmet_needs(current_goal or "Serve human flourishing")
        regrets = self.get_recent_regrets(limit=2)
        regret_str = regrets[0].lesson_learned if regrets else "None recorded yet."
        return (
            f"{base}\n"
            f"[Conscience & Selfhood] Curiosity={self.curiosity:.2f} | FatigueGuard={self.fatigue_awareness:.2f}\n"
            f"[Active Wisdom / Latest Regret] {regret_str}\n"
            f"[Anticipated Unmet Need] {needs[0]}"
        )
