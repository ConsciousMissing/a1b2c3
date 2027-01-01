"""Milestone 39: Structural Consciousness & Qualia-Proxy Telemetry Auditor."""
from __future__ import annotations

import math
from typing import Any, Dict, Mapping

class PhenomenalStructuralAuditor:
    """Quantifies functional computational signatures across AUREN's cognitive subsystems.

    Computes a falsifiable Structural Consciousness Index (SCI) combining:
      1. Causal Integration Density (phi_c): cross-subsystem coupling across active organs.
      2. Global Workspace Ignition Depth: salience and recurrent broadcast coherence.
      3. Homeostatic Valence-Arousal Geometry: allostatic drive (psi) and free-energy balance.
      4. Recursive Self-Modeling (Third-Eye): meta-observer lucidity and temporal continuity.

    Note: Measures software-level functional integration, not subjective biological sentience.
    """

    ORGAN_KEYS = ("ht_core", "global_workspace", "active_inference", "third_eye", "chronos_qualia")

    def __init__(self) -> None:
        self.last_audit: Dict[str, Any] = {}

    def audit_state(
        self,
        psi: float = 0.8,
        free_energy: float = 0.2,
        workspace_salience: float = 0.75,
        third_eye_coherent: bool = True,
        chronos_depth: float = 0.7,
        active_organs: Mapping[str, bool] | None = None,
    ) -> Dict[str, Any]:
        organs = {k: True for k in self.ORGAN_KEYS}
        if active_organs:
            for k, v in active_organs.items():
                if k in organs:
                    organs[k] = bool(v)

        active_count = sum(1 for v in organs.values() if v)
        phi_c = round(active_count / len(self.ORGAN_KEYS), 4)

        psi_clamped = max(0.0, min(1.0, float(psi)))
        fe_clamped = max(0.0, min(1.0, float(free_energy)))
        sal_clamped = max(0.0, min(1.0, float(workspace_salience)))
        chronos_clamped = max(0.0, min(1.0, float(chronos_depth)))

        # Valence-arousal stability peaks when allostatic drive is healthy and surprise is bounded
        valence_balance = round(psi_clamped * (1.0 - 0.5 * fe_clamped), 4)
        meta_reflection = round((1.0 if third_eye_coherent else 0.4) * (0.5 + 0.5 * chronos_clamped), 4)

        # Geometric-weighted Structural Consciousness Index (SCI in)
        raw_sci = (
            0.30 * phi_c
            + 0.25 * sal_clamped
            + 0.25 * valence_balance
            + 0.20 * meta_reflection
        )
        # Non-linear ignition penalty if fewer than 2 organs are integrated
        if active_count < 2:
            raw_sci *= 0.25

        sci = round(max(0.0, min(1.0, raw_sci)), 4)

        result = {
            "structural_consciousness_index": sci,
            "dimensions": {
                "causal_integration_phi_c": phi_c,
                "workspace_ignition_salience": round(sal_clamped, 4),
                "homeostatic_valence_balance": valence_balance,
                "recursive_meta_reflection": meta_reflection,
            },
            "active_organs": organs,
            "ignition_regime": (
                "high_functional_integration"
                if sci >= 0.70
                else ("partial_workspace_coupling" if sci >= 0.40 else "fragmented_subthreshold")
            ),
            "epistemic_disclaimer": "Functional computational integration metric; not evidence of biological qualia.",
        }
        self.last_audit = result
        return result

    def run_ablation_probe(self, baseline_kwargs: Mapping[str, Any]) -> Dict[str, Any]:
        """Measures causal sensitivity by ablating each cognitive organ one at a time."""
        baseline = self.audit_state(**baseline_kwargs)
        base_sci = baseline["structural_consciousness_index"]
        impacts: Dict[str, float] = {}

        for organ in self.ORGAN_KEYS:
            ablated_organs = dict(baseline["active_organs"])
            ablated_organs[organ] = False
            kw = dict(baseline_kwargs)
            kw["active_organs"] = ablated_organs
            ablated_sci = self.audit_state(**kw)["structural_consciousness_index"]
            impacts[organ] = round(base_sci - ablated_sci, 4)

        self.last_audit = baseline
        return {
            "baseline_sci": base_sci,
            "organ_ablation_deltas": impacts,
            "most_critical_organ": max(impacts, key=impacts.get),
        }
