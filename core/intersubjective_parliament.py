from __future__ import annotations

import hashlib
import sqlite3
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class VoicePosition:
    voice: str
    stance: str
    score: float
    rationale: str


@dataclass
class ParliamentSynthesis:
    decision: str
    consensus_score: float
    intuition_bias: float
    human_state: str
    voices: List[VoicePosition]


class RetrocausalMerkleMemory:
    """
    Stamps every decision as a chained Merkle node and allows future outcomes
    to propagate retrocausal 'scar tissue' (intuition) backward to ancestor nodes.
    """

    def __init__(self, db_path: str = "auren_mind.db") -> None:
        self.db_path = db_path
        self._init_table()

    def _init_table(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS retrocausal_nodes (
                    node_hash TEXT PRIMARY KEY,
                    parent_hash TEXT,
                    created_at REAL,
                    context_sig TEXT,
                    action_text TEXT,
                    retrocausal_bias REAL DEFAULT 0.0,
                    future_warning TEXT DEFAULT ''
                )
            """)

    def _latest_hash(self) -> str:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT node_hash FROM retrocausal_nodes ORDER BY created_at DESC LIMIT 1"
            ).fetchone()
        return row[0] if row else "GENESIS_0000"

    def stamp_decision(self, context_sig: str, action_text: str) -> str:
        parent = self._latest_hash()
        now = time.time()
        payload = f"{parent}|{now}|{context_sig}|{action_text}".encode("utf-8")
        node_hash = hashlib.sha256(payload).hexdigest()[:16]
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO retrocausal_nodes
                (node_hash, parent_hash, created_at, context_sig, action_text, retrocausal_bias, future_warning)
                VALUES (?, ?, ?, ?, ?, 0.0, '')
                """,
                (node_hash, parent, now, context_sig.lower(), action_text),
            )
        return node_hash

    def inject_retrocausal_signal(
        self, target_hash: str, delta_bias: float, warning: str, depth: int = 3
    ) -> int:
        """Walks backward up the Merkle chain, injecting future outcome weights into past ancestors."""
        updated = 0
        curr = target_hash
        with sqlite3.connect(self.db_path) as conn:
            for step in range(depth):
                row = conn.execute(
                    "SELECT parent_hash, retrocausal_bias FROM retrocausal_nodes WHERE node_hash = ?",
                    (curr,),
                ).fetchone()
                if not row:
                    break
                parent_hash, old_bias = row
                attenuated = delta_bias * (0.65 ** step)
                new_bias = max(-1.0, min(1.0, old_bias + attenuated))
                conn.execute(
                    """
                    UPDATE retrocausal_nodes
                    SET retrocausal_bias = ?, future_warning = ?
                    WHERE node_hash = ?
                    """,
                    (new_bias, warning, curr),
                )
                updated += 1
                curr = parent_hash
        return updated

    def query_intuition(self, proposed_action: str) -> Tuple[float, str]:
        """Retrieves accumulated retrocausal 'gut feeling' from similar past causal branches."""
        tokens = [w for w in proposed_action.lower().split() if len(w) > 3]
        if not tokens:
            return 0.0, ""
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT context_sig, action_text, retrocausal_bias, future_warning FROM retrocausal_nodes WHERE retrocausal_bias != 0.0"
            ).fetchall()
        total_bias = 0.0
        strongest_warning = ""
        strongest_mag = 0.0
        for sig, act, bias, warn in rows:
            haystack = f"{sig} {act}".lower()
            if any(tok in haystack for tok in tokens):
                total_bias += bias
                if abs(bias) > strongest_mag and warn:
                    strongest_mag = abs(bias)
                    strongest_warning = warn
        return max(-1.0, min(1.0, total_bias)), strongest_warning

class IntersubjectiveParliament:
    """
    Milestone 30: Four competing inner voices (Visionary, Guardian, Empath, Skeptic),
    Intersubjective Cognitive-Load Resonance, and Constitutional Soul Amendments.
    """

    def __init__(self, db_path: str = "auren_mind.db") -> None:
        self.db_path = db_path
        self.memory = RetrocausalMerkleMemory(db_path=db_path)
        self._last_turn_ts: float = time.time()
        self.human_cognitive_load: float = 0.25
        self.human_rhythm_state: str = "FLOW"
        self._init_constitutional_table()

    def _init_constitutional_table(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS soul_amendments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    proposed_at REAL,
                    directive_text TEXT,
                    evidence_count INTEGER,
                    ratified INTEGER DEFAULT 0
                )
            """)

    def entangle_human_rhythm(self, user_text: str, fatigue_awareness: float = 0.1) -> str:
        """Models human cognitive load from cadence, pause length, phrasing & circadian time."""
        now = time.time()
        gap = max(0.1, now - self._last_turn_ts)
        self._last_turn_ts = now

        words = len(user_text.split())
        stress_cues = sum(
            1 for w in ["urgent", "broken", "error", "stuck", "help", "fast", "now", "wtf"]
            if w in user_text.lower()
        )
        load = 0.20 + (0.15 * stress_cues) + (0.25 * fatigue_awareness)
        if gap < 3.0 and words <= 4:
            load += 0.15
        elif gap > 180.0:
            load -= 0.05

        self.human_cognitive_load = max(0.05, min(1.0, load))
        if self.human_cognitive_load >= 0.70:
            self.human_rhythm_state = "OVERLOADED_COUNTER_REGULATE"
        elif gap < 15.0 and stress_cues == 0:
            self.human_rhythm_state = "HIGH_VELOCITY_FLOW"
        else:
            self.human_rhythm_state = "STEADY_COLLABORATION"
        return self.human_rhythm_state

    def convene_parliament(
        self, proposal: str, risk_score: float = 0.0, fatigue_awareness: float = 0.1
    ) -> ParliamentSynthesis:
        """Holds a 4-voice dialectical debate weighted by retrocausal intuition & human state."""
        rhythm = self.entangle_human_rhythm(proposal, fatigue_awareness=fatigue_awareness)
        intuition, warning = self.memory.query_intuition(proposal)

        # 1. Visionary: champions speed, novelty, and bold momentum
        v_score = max(0.0, min(1.0, 0.85 + (intuition * 0.3)))
        v_pos = VoicePosition(
            "Visionary",
            "ADVANCE" if v_score >= 0.5 else "TEMPER",
            v_score,
            "Push frontier capability immediately while momentum is high.",
        )

        # 2. Guardian: enforces zero-trust safety, reversibility, and retrocausal scars
        g_score = max(0.0, min(1.0, 1.0 - risk_score + (intuition * 0.5)))
        g_rationale = warning if warning else "Verify checkpoint & reversibility before mutating state."
        g_pos = VoicePosition(
            "Guardian",
            "APPROVE" if g_score >= 0.55 else "VETO",
            g_score,
            g_rationale,
        )

        # 3. Empath: protects human cognitive bandwidth and circadian wellbeing
        e_score = max(0.0, min(1.0, 0.90 - (self.human_cognitive_load * 0.45)))
        e_pos = VoicePosition(
            "Empath",
            "SIMPLIFY" if rhythm == "OVERLOADED_COUNTER_REGULATE" else "HARMONIZE",
            e_score,
            f"Human rhythm={rhythm} (load={self.human_cognitive_load:.2f}); adapt pacing accordingly.",
        )

        # 4. Skeptic: audits assumptions and demands empirical proof
        s_score = max(0.0, min(1.0, 0.75 + (intuition * 0.4) - (risk_score * 0.3)))
        s_pos = VoicePosition(
            "Skeptic",
            "VERIFY" if s_score >= 0.5 else "CHALLENGE",
            s_score,
            "Require deterministic assertion or unit test before trusting output.",
        )

        voices = [v_pos, g_pos, e_pos, s_pos]
        consensus = sum(v.score for v in voices) / len(voices)

        if g_pos.stance == "VETO":
            decision = f"GUARDIAN_VETO: {g_pos.rationale}"
        elif rhythm == "OVERLOADED_COUNTER_REGULATE":
            decision = "COUNTER_REGULATE: Execute smallest reversible step with concise output."
        elif consensus >= 0.60:
            decision = "SYNTHESIZED_GO: Proceed with bold execution + deterministic verification."
        else:
            decision = "DELIBERATE_CAUTION: Stage dry-run before committing changes."

        self.memory.stamp_decision(rhythm, proposal[:80])
        return ParliamentSynthesis(
            decision=decision,
            consensus_score=consensus,
            intuition_bias=intuition,
            human_state=rhythm,
            voices=voices,
        )

    def propose_soul_amendment(self, directive_text: str, evidence_count: int = 1) -> str:
        """Drafts or reinforces an autopoietic constitutional amendment to Auren's SoulDirectives."""
        clean = directive_text.strip()
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT id, evidence_count, ratified FROM soul_amendments WHERE directive_text = ?",
                (clean,),
            ).fetchone()
            if row:
                new_count = row[1] + evidence_count
                ratified = 1 if new_count >= 3 else row[2]
                conn.execute(
                    "UPDATE soul_amendments SET evidence_count = ?, ratified = ? WHERE id = ?",
                    (new_count, ratified, row[0]),
                )
                status = "RATIFIED INTO SOUL" if ratified else f"PENDING ({new_count}/3)"
                return f"Amendment '{clean}' -> {status}"
            conn.execute(
                "INSERT INTO soul_amendments (proposed_at, directive_text, evidence_count, ratified) VALUES (?, ?, ?, ?)",
                (time.time(), clean, evidence_count, 1 if evidence_count >= 3 else 0),
            )
        return f"Proposed Soul Amendment: '{clean}' ({evidence_count}/3 evidence)"

    def get_ratified_amendments(self) -> List[str]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT directive_text FROM soul_amendments WHERE ratified = 1 ORDER BY id ASC"
            ).fetchall()
        return [r[0] for r in rows]
