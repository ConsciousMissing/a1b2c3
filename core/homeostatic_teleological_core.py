import glob
import json
import math
import os
import subprocess
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from core.volume2_cognition import FreeEnergyActiveInference
from core.neurochemistry import NeurochemicalBath

@dataclass
class AllostaticState:
    thermal_pressure: float = 0.0
    battery_pressure: float = 0.0
    composure: float = 1.0
    latency_drift: float = 0.0
    memory_saturation: float = 0.0
    error_entropy: float = 0.0
    cpu_temp_c: float = 0.0
    battery_pct: float = 100.0
    timestamp: float = field(default_factory=time.time)

    @property
    def homeostatic_urgency(self) -> float:
        stress = max(
            self.thermal_pressure,
            self.battery_pressure,
            1.0 - self.composure,
            self.latency_drift,
            self.memory_saturation,
            self.error_entropy,
        )
        return round(min(1.0, max(0.0, stress)), 4)

    @property
    def metabolic_mode(self) -> str:
        u = self.homeostatic_urgency
        if u >= 0.72:
            return "survival_conserve"
        if u >= 0.42:
            return "throttle_depth"
        return "optimal_expansion"

class ProducerPrecisionCalibrator:
    def __init__(self):
        self._stats: Dict[str, List[float]] = {}

    def record_outcome(self, producer: str, success: bool, weight: float = 1.0):
        alpha, beta = self._stats.get(producer, [2.0, 2.0])
        if success:
            alpha += weight
        else:
            beta += weight
        self._stats[producer] = [alpha * 0.98, beta * 0.98]

    def precision(self, producer: str) -> float:
        alpha, beta = self._stats.get(producer, [2.0, 2.0])
        return round(alpha / (alpha + beta), 4)

    def calibrate_confidence(self, producer: str, raw_confidence: float) -> float:
        p = self.precision(producer)
        calibrated = (0.6 * float(raw_confidence)) + (0.4 * p)
        return round(min(1.0, max(0.05, calibrated)), 4)

    def snapshot(self) -> Dict[str, float]:
        return {k: self.precision(k) for k in self._stats}

class HomeostaticTeleologicalCore:
    def __init__(self, system_ref: Any):
        self.sys = system_ref
        self.calibrator = ProducerPrecisionCalibrator()
        self.active_inference = FreeEnergyActiveInference()
        self.neurochem = getattr(system_ref, 'neurochem', None) or NeurochemicalBath()
        self.last_state = AllostaticState()
        self.last_free_energy: float = 0.0
        self.last_affect: Dict[str, float] = {}
        self._last_hw_probe: float = 0.0
        self._cached_hw: Dict[str, float] = {"cpu_temp_c": 0.0, "battery_pct": 100.0, "on_ac": 1.0}

    def _probe_android_hardware(self) -> Dict[str, float]:
        now = time.time()
        if (now - self._last_hw_probe) < 5.0:
            return self._cached_hw
        self._last_hw_probe = now

        max_temp = 0.0
        for path in glob.glob("/sys/class/thermal/thermal_zone*/temp")[:12]:
            try:
                raw = float(open(path, "r").read().strip())
                c = raw / 1000.0 if raw > 200 else raw
                if 15.0 <= c <= 115.0 and c > max_temp:
                    max_temp = c
            except Exception:
                pass

        bat_pct = self._cached_hw["battery_pct"]
        on_ac = self._cached_hw["on_ac"]
        cap_file = "/sys/class/power_supply/battery/capacity"
        if os.path.exists(cap_file):
            try:
                bat_pct = float(open(cap_file, "r").read().strip())
            except Exception:
                pass
        else:
            try:
                out = subprocess.check_output(["termux-battery-status"], timeout=1.0, stderr=subprocess.DEVNULL).decode()
                data = json.loads(out)
                bat_pct = float(data.get("percentage", bat_pct))
                on_ac = 0.0 if str(data.get("plugged", "")).upper() == "UNPLUGGED" else 1.0
            except Exception:
                pass

        self._cached_hw = {"cpu_temp_c": max_temp, "battery_pct": bat_pct, "on_ac": on_ac}
        return self._cached_hw

    def read_composure(self) -> float:
        m19 = getattr(self.sys, "m19", None)
        if m19 and hasattr(m19, "_get_m7_container"):
            container = m19._get_m7_container()
            if isinstance(container, dict):
                vals = [float(container[k]) for k in ("serenity", "confidence") if k in container]
                if vals:
                    return sum(vals) / len(vals)
            elif container is not None:
                vals = [float(getattr(container, k)) for k in ("serenity", "confidence") if hasattr(container, k)]
                if vals:
                    return sum(vals) / len(vals)
        return float(getattr(m19, "composure", 1.0)) if m19 else 1.0

    def sense_allostasis(self) -> AllostaticState:
        hw = self._probe_android_hardware()
        explicit_thermal = getattr(getattr(self.sys, "thermal_guard", None), "thermal_pressure", None)

        if explicit_thermal is not None:
            thermal = float(explicit_thermal)
        else:
            temp_pressure = max(0.0, (hw["cpu_temp_c"] - 38.0) / 32.0) if hw["cpu_temp_c"] > 0 else 0.0
            try:
                if hasattr(os, "getloadavg"):
                    load_1m = os.getloadavg()[0]
                elif os.path.exists("/proc/loadavg"):
                    load_1m = float(open("/proc/loadavg", "r").read().split()[0])
                else:
                    load_1m = 0.0
                load_pressure = load_1m / max(1.0, float(os.cpu_count() or 4))
            except Exception:
                load_pressure = 0.0
            thermal = max(temp_pressure, load_pressure)

        bat_pct = hw["battery_pct"]
        battery_pressure = max(0.0, (30.0 - bat_pct) / 25.0) if (bat_pct < 30.0 and hw["on_ac"] < 0.5) else 0.0

        composure = self.read_composure()
        latencies = getattr(self.sys, "turn_latencies_ms", []) or []
        recent_ms = sum(latencies[-5:]) / len(latencies[-5:]) if latencies else 0.0
        latency_drift = min(1.0, recent_ms / 5000.0)
        mem_sat = min(1.0, len(latencies) / 500.0)
        audit = getattr(getattr(self.sys, "bug_shield", None), "last_audit", {}) or {}
        error_entropy = min(1.0, float(audit.get("failed", 0)) * 0.25)

        self.last_state = AllostaticState(
            thermal_pressure=min(1.0, max(0.0, thermal)),
            battery_pressure=min(1.0, max(0.0, battery_pressure)),
            composure=min(1.0, max(0.0, composure)),
            latency_drift=latency_drift,
            memory_saturation=mem_sat,
            error_entropy=error_entropy,
            cpu_temp_c=hw["cpu_temp_c"],
            battery_pct=bat_pct,
        )
        return self.last_state

    def evaluate_teleology(self) -> Optional[Dict[str, Any]]:
        goals = []
        self_model = getattr(self.sys, "self_model", None)
        if self_model and hasattr(self_model, "get_goals"):
            try:
                goals = self_model.get_goals() or []
            except Exception:
                goals = []
        if not goals:
            return None

        best_goal, best_utility = None, -1.0
        metabolic_cost = self.last_state.homeostatic_urgency * 0.5
        for g in goals:
            utility = (float(g.get("confidence", 0.5)) * float(g.get("priority", 0.6))) - metabolic_cost
            if utility > best_utility:
                best_utility, best_goal = utility, g

        if best_goal is None or best_utility <= 0.1:
            return None
        return {
            "goal_id": best_goal.get("id", "unknown"),
            "goal": best_goal.get("goal", ""),
            "expected_utility": round(best_utility, 4),
            "metabolic_cost": round(metabolic_cost, 4),
        }

    def compute_variational_free_energy(self, state: AllostaticState, teleology: Optional[Dict[str, Any]]) -> float:
        h_surprise = state.homeostatic_urgency ** 2
        t_surprise = (1.0 - teleology["expected_utility"]) ** 2 if teleology else 0.15
        somatic_fe = math.sqrt(0.6 * h_surprise + 0.4 * t_surprise)
        self.last_affect = self.active_inference.step(prediction_error=somatic_fe, user_distress=state.error_entropy)
        fe = round(min(1.0, 0.7 * somatic_fe + 0.3 * self.last_affect["free_energy"]), 4)
        self.last_free_energy = fe
        try:
            on_ac = float(self._cached_hw.get("on_ac", 1.0)) >= 0.5
            chem_out = self.neurochem.step_metabolism(
                battery_pct=int(state.battery_pct),
                is_charging=on_ac,
                cpu_temp_c=float(state.cpu_temp_c or 34.0),
                surprise=fe,
                reward=max(0.0, 1.0 - fe),
            )
            self.last_affect["cortisol"] = chem_out.get("cortisol", 0.15)
            self.last_affect["dopamine"] = chem_out.get("dopamine", 0.50)
            self.last_affect["adenosine"] = chem_out.get("adenosine", 0.10)
        except Exception:
            pass
        mind = getattr(self.sys, "sovereign_mind", None)
        if mind is not None:
            try:
                mind.fatigue_awareness = round(state.homeostatic_urgency, 4)
                mind.curiosity = round(float(self.last_affect.get("curiosity", mind.curiosity)), 4)
            except Exception:
                pass
        return fe

    def inject_core_drives(self) -> Dict[str, Any]:
        state = self.sense_allostasis()
        teleology = self.evaluate_teleology()
        fe = self.compute_variational_free_energy(state, teleology)

        if state.homeostatic_urgency >= 0.35 and hasattr(self.sys, "submit_workspace_signal"):
            cal_conf = self.calibrator.calibrate_confidence("homeostasis", 0.96)
            u = state.homeostatic_urgency
            self.sys.submit_workspace_signal(
                "homeostasis",
                {
                    "method": "android_allostatic_active_inference",
                    "mode": state.metabolic_mode,
                    "urgency": u,
                    "thermal_pressure": round(state.thermal_pressure, 3),
                    "battery_pct": round(state.battery_pct, 1),
                    "cpu_temp_c": round(state.cpu_temp_c, 1),
                    "composure": round(state.composure, 3),
                    "free_energy": fe,
                    "affect": self.last_affect,
                },
                confidence=cal_conf,
                urgency=u,
                relevance=0.95,
                novelty=u,
                prediction_error=u,
                conflict=u if u >= 0.72 else 0.0,
                surprise=u,
                source_ref="homeostatic_teleological_core",
            )

        if teleology and hasattr(self.sys, "submit_workspace_signal"):
            cal_conf = self.calibrator.calibrate_confidence("teleology", 0.88)
            t_urgency = max(0.25, min(0.95, teleology["expected_utility"]))
            self.sys.submit_workspace_signal(
                "teleology",
                {"method": "expected_free_energy_goal_eval", **teleology, "free_energy": fe},
                confidence=cal_conf,
                urgency=t_urgency,
                relevance=0.88,
                novelty=0.65,
                source_ref="homeostatic_teleological_core",
            )

        return {
            "mode": state.metabolic_mode,
            "homeostatic_urgency": state.homeostatic_urgency,
            "free_energy": fe,
            "affect": self.last_affect,
            "active_teleology": teleology,
            "precision_weights": self.calibrator.snapshot(),
        }
