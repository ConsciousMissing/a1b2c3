"""Milestone 39: Counterfactual Horizon Simulator ('Mental Rehearsal')."""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Sequence

class CounterfactualHorizonSimulator:
    """Rolls forward multi-step state trajectories and prunes branches violating safety/allostatic bounds."""

    def __init__(self, max_temp_c: float = 47.0, min_battery_pct: float = 15.0) -> None:
        self.max_temp_c = float(max_temp_c)
        self.min_battery_pct = float(min_battery_pct)

    def simulate_branches(
        self,
        initial_state: Mapping[str, float],
        candidate_actions: Sequence[Mapping[str, Any]],
        horizon_steps: int = 5,
    ) -> Dict[str, Any]:
        steps = max(1, min(50, int(horizon_steps)))
        evaluated: List[Dict[str, Any]] = []

        for action in candidate_actions:
            name = str(action.get("name", "unnamed_action"))
            delta_temp = float(action.get("delta_temp_per_step", 0.0))
            delta_batt = float(action.get("delta_battery_per_step", -0.5))
            reward_per_step = float(action.get("reward_per_step", 1.0))
            risk_factor = float(action.get("collision_risk", 0.0))

            temp = float(initial_state.get("temp_c", 30.0))
            batt = float(initial_state.get("battery_pct", 90.0))
            cumulative_reward = 0.0
            violation: str | None = None

            for step in range(1, steps + 1):
                temp += delta_temp
                batt += delta_batt
                if temp >= self.max_temp_c:
                    violation = f"thermal_exceedance_step_{step}:{temp:.1f}C"
                    break
                if batt <= self.min_battery_pct:
                    violation = f"battery_depletion_step_{step}:{batt:.1f}%"
                    break
                if risk_factor >= 0.5:
                    violation = f"high_collision_risk:{risk_factor:.2f}"
                    break
                cumulative_reward += reward_per_step * (1.0 - 0.5 * risk_factor)

            safe = violation is None
            evaluated.append({
                "action": name,
                "safe": safe,
                "violation": violation,
                "projected_temp_c": round(temp, 2),
                "projected_battery_pct": round(batt, 2),
                "expected_utility": round(cumulative_reward if safe else -100.0, 4),
            })

        safe_branches = [b for b in evaluated if b["safe"]]
        safe_branches.sort(key=lambda b: b["expected_utility"], reverse=True)
        best = safe_branches[0] if safe_branches else None

        return {
            "horizon_steps": steps,
            "selected_action": best["action"] if best else "hold_and_stabilize",
            "safe_branch_count": len(safe_branches),
            "pruned_branch_count": len(evaluated) - len(safe_branches),
            "branches": evaluated,
        }
