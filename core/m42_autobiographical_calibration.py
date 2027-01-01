"""Milestone 42: Autobiographical Continuity & Epistemic Calibration Auditor."""
from __future__ import annotations

from typing import Any, Dict, List


class AutobiographicalCalibrationAuditor:
    """Tracks predicted confidence vs. physical outcomes to calibrate self-trust over time."""

    def __init__(self) -> None:
        self.records: List[Dict[str, Any]] = []

    def record_outcome(self, domain: str, predicted_confidence: float, succeeded: bool) -> Dict[str, Any]:
        conf = max(0.0, min(1.0, float(predicted_confidence)))
        outcome = 1.0 if succeeded else 0.0
        brier_error = round((conf - outcome) ** 2, 4)
        entry = {
            "domain": str(domain or "general"),
            "predicted_confidence": round(conf, 4),
            "succeeded": bool(succeeded),
            "brier_error": brier_error,
        }
        self.records.append(entry)
        return entry

    def summarize_autobiography(self) -> Dict[str, Any]:
        if not self.records:
            return {
                "total_episodes": 0,
                "mean_brier_error": 0.0,
                "calibration_score": 1.0,
                "confidence_multiplier": 1.0,
                "status": "uncalibrated_baseline",
            }

        n = len(self.records)
        mean_brier = sum(r["brier_error"] for r in self.records) / n
        calibration_score = round(max(0.0, 1.0 - mean_brier), 4)
        mean_conf = sum(r["predicted_confidence"] for r in self.records) / n
        actual_rate = sum(1.0 for r in self.records if r["succeeded"]) / n
        bias = mean_conf - actual_rate
        multiplier = round(max(0.5, min(1.05, 1.0 - 0.5 * bias)), 4)

        return {
            "total_episodes": n,
            "actual_success_rate": round(actual_rate, 4),
            "mean_predicted_confidence": round(mean_conf, 4),
            "mean_brier_error": round(mean_brier, 4),
            "calibration_score": calibration_score,
            "confidence_multiplier": multiplier,
            "status": "well_calibrated" if calibration_score >= 0.80 else "recalibrating",
        }
