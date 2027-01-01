"""Milestone 41: Offline Dream Consolidation & Cross-Organ Causal Binding."""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Sequence

class DreamConsolidationEngine:
    """Replays episodic journal logs during idle/rest phases to extract insights and measure organ coupling."""

    def consolidate(self, entries: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        if not entries:
            return {
                "replayed_count": 0,
                "dominant_categories": {},
                "mean_sci": 0.0,
                "causal_binding_score": 0.0,
                "consolidated_lessons": [],
            }

        cat_counts = Counter(str(e.get("category", "unknown")) for e in entries)
        sci_values: List[float] = []
        interventions: List[str] = []

        for e in entries:
            payload = e.get("payload") or {}
            if "sci" in payload:
                sci_values.append(float(payload["sci"]))
            interv = str(payload.get("meta_intervention", "none"))
            if interv and interv != "none":
                interventions.append(interv)

        mean_sci = round(sum(sci_values) / len(sci_values), 4) if sci_values else 0.5
        diversity_ratio = min(1.0, len(cat_counts) / 4.0)
        causal_binding = round(0.6 * mean_sci + 0.4 * diversity_ratio, 4)

        lessons: List[str] = [
            f"Dominant cognitive channel: {cat_counts.most_common(1)[0][0]} ({cat_counts.most_common(1)[0][1]} events).",
            f"Mean Structural Consciousness Index across {len(entries)} entries: {mean_sci}.",
        ]
        if interventions:
            lessons.append(f"Detected {len(interventions)} Third-Eye self-corrections ({Counter(interventions).most_common(1)[0][0]}).")

        return {
            "replayed_count": len(entries),
            "dominant_categories": dict(cat_counts),
            "mean_sci": mean_sci,
            "causal_binding_score": causal_binding,
            "consolidated_lessons": lessons,
        }
