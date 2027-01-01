"""Milestone 38: Variational Free-Energy & Active Inference Engine."""
from __future__ import annotations

import math
from typing import Dict, Mapping


class ActiveInferenceEngine:
    """Computes variational surprise / free energy and selects epistemic vs. pragmatic policy."""

    def __init__(self, surprise_threshold: float = 0.45) -> None:
        self.surprise_threshold = float(surprise_threshold)
        self.beliefs: Dict[str, float] = {
            "temp_c": 30.0,
            "battery_pct": 90.0,
            "g_norm": 1.0,
            "motion_score": 0.0,
        }
        self.precisions: Dict[str, float] = {
            "temp_c": 0.08,
            "battery_pct": 0.04,
            "g_norm": 1.2,
            "motion_score": 1.5,
        }
        self.last_free_energy: float = 0.0

    def infer_step(
        self,
        observations: Mapping[str, float],
        learning_rate: float = 0.35,
    ) -> Dict[str, object]:
        lr = max(0.01, min(1.0, float(learning_rate)))
        prediction_errors: Dict[str, float] = {}
        weighted_sq_error = 0.0
        count = 0

        for key, raw_obs in observations.items():
            obs = float(raw_obs)
            prior = self.beliefs.get(key, obs)
            precision = self.precisions.get(key, 1.0)
            err = obs - prior
            prediction_errors[key] = round(err, 4)
            weighted_sq_error += precision * (err * err)
            count += 1
            # Predictive coding belief update
            self.beliefs[key] = round(prior + lr * err, 4)

        raw_fe = weighted_sq_error / max(1, count)
        free_energy = round(1.0 - math.exp(-raw_fe), 4)
        self.last_free_energy = free_energy

        if free_energy >= self.surprise_threshold:
            policy = "epistemic_sample"
            action = "increase_sensor_poll_and_verify_environment"
        else:
            policy = "pragmatic_exploit"
            action = "proceed_with_scheduled_goal"

        return {
            "free_energy": free_energy,
            "surprise_exceeded": free_energy >= self.surprise_threshold,
            "policy": policy,
            "recommended_action": action,
            "prediction_errors": prediction_errors,
            "updated_beliefs": dict(self.beliefs),
        }
