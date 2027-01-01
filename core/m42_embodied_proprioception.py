"""Milestone 42: Embodied Sensorimotor Proprioception & Somatic Body-Schema."""
from __future__ import annotations

import math
from typing import Any, Dict, Optional
from core.m37_sensor_fusion import SensorFusionSafetyWatchdog
from core.m40_continuity_journal import ContinuitySelfJournal


class EmbodiedProprioceptionEngine:
    """Fuses physical IMU, thermal, battery, and actuator feedback into a somatic body-schema."""

    def __init__(
        self,
        watchdog: Optional[SensorFusionSafetyWatchdog] = None,
        journal: Optional[ContinuitySelfJournal] = None,
    ) -> None:
        self.watchdog = watchdog or SensorFusionSafetyWatchdog()
        self.journal = journal
        self.last_body_state: Dict[str, Any] = {}

    def sense_body(
        self,
        ax: float = 0.0,
        ay: float = 0.0,
        az: float = 9.80665,
        temp_c: float = 30.0,
        battery_pct: float = 90.0,
        requested_duty: float = 0.0,
        actual_duty: float = 0.0,
    ) -> Dict[str, Any]:
        safety = self.watchdog.evaluate_step(
            ax=ax,
            ay=ay,
            az=az,
            temp_c=temp_c,
            requested_duty=requested_duty,
        )
        g_norm = safety["g_norm"]
        mag = math.sqrt(ax * ax + ay * ay + az * az) or 9.80665
        cos_tilt = max(-1.0, min(1.0, float(az) / mag))
        tilt_deg = round(math.degrees(math.acos(cos_tilt)), 2)

        safe_cmd = float(safety["safe_motor_duty"])
        act_val = max(0.0, min(1.0, float(actual_duty)))
        agency_alignment = round(1.0 - min(1.0, abs(safe_cmd - act_val)), 4)

        thermal_stress = max(0.0, min(1.0, (float(temp_c) - 25.0) / 25.0))
        battery_stress = max(0.0, min(1.0, (100.0 - float(battery_pct)) / 100.0))
        tilt_stress = max(0.0, min(1.0, tilt_deg / 90.0))
        somatic_stress = round(0.45 * thermal_stress + 0.35 * battery_stress + 0.20 * tilt_stress, 4)

        if safety["estop_latched"]:
            posture = "estop_protected_halt"
        elif tilt_deg > 45.0:
            posture = "high_inclination_alert"
        elif abs(g_norm - 1.0) > 0.25:
            posture = "dynamic_locomotion"
        else:
            posture = "upright_grounded"

        state = {
            "posture": posture,
            "tilt_deg": tilt_deg,
            "g_norm": g_norm,
            "temp_c": round(float(temp_c), 2),
            "battery_pct": round(float(battery_pct), 2),
            "somatic_stress": somatic_stress,
            "sensorimotor_agency": agency_alignment,
            "safety_envelope": safety,
        }
        self.last_body_state = state

        if self.journal is not None:
            self.journal.log_event(
                category="embodied_proprioception",
                summary=f"Body={posture} | tilt={tilt_deg}deg | stress={somatic_stress} | agency={agency_alignment}",
                payload=state,
            )

        return state
