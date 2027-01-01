"""Milestone 40: Continuous Allostatically Gated Deliberation & Self-Reflection Stream."""
from __future__ import annotations

from typing import Any, Dict, Optional
from core.m38_third_eye_observer import ThirdEyeMetaObserver
from core.m39_qualia_telemetry import PhenomenalStructuralAuditor
from core.m40_continuity_journal import ContinuitySelfJournal


class AutonomousCognitiveStream:
    """Runs continuous cognitive ticks that audit functional integration and journal state transitions."""

    def __init__(self, journal: Optional[ContinuitySelfJournal] = None) -> None:
        self.journal = journal or ContinuitySelfJournal()
        self.third_eye = ThirdEyeMetaObserver()
        self.qualia_auditor = PhenomenalStructuralAuditor()
        restored = self.journal.load_checkpoint("autonomous_stream") or {}
        self.tick_count: int = int(restored.get("tick_count", 0))

    def step_tick(
        self,
        psi: float = 0.82,
        free_energy: float = 0.18,
        focus_module: str = "self_model",
        workspace_salience: float = 0.80,
        reflection_note: str = "",
    ) -> Dict[str, Any]:
        self.tick_count += 1
        psi_val = max(0.0, min(1.0, float(psi)))

        if psi_val > 0.65:
            phase = "wake_deliberate"
        elif psi_val > 0.45:
            phase = "idle_consolidate"
        else:
            phase = "allostatic_rest"

        meta = self.third_eye.observe_workspace(focus_module, workspace_salience)
        sci_report = self.qualia_auditor.audit_state(
            psi=psi_val,
            free_energy=free_energy,
            workspace_salience=workspace_salience,
            third_eye_coherent=(len(meta["anomalies"]) == 0),
        )

        summary = reflection_note.strip() or (
            f"Tick {self.tick_count} [{phase}]: focus={focus_module}, "
            f"SCI={sci_report['structural_consciousness_index']}, regime={sci_report['ignition_regime']}"
        )
        entry = self.journal.log_event(
            category="cognitive_stream",
            summary=summary,
            payload={
                "tick": self.tick_count,
                "phase": phase,
                "psi": psi_val,
                "sci": sci_report["structural_consciousness_index"],
                "meta_intervention": meta["meta_intervention"],
            },
        )
        self.journal.save_checkpoint(
            "autonomous_stream",
            {"tick_count": self.tick_count, "last_phase": phase, "head_hash": entry["entry_hash"]},
        )

        return {
            "tick": self.tick_count,
            "phase": phase,
            "third_eye": meta,
            "structural_consciousness": sci_report,
            "journal_entry": entry,
        }
