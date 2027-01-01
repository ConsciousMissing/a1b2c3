import math
from typing import Any, Dict, List

class SensorFusionSafetyWatchdog:
    """Fuses IMU acceleration, thermal velocity, and motor duty into a deterministic safety envelope."""

    def __init__(self, max_g_spike: float = 3.2, max_temp_c: float = 48.0, min_freefall_g: float = 0.25) -> None:
        self.max_g_spike = float(max_g_spike)
        self.max_temp_c = float(max_temp_c)
        self.min_freefall_g = float(min_freefall_g)
        self.estop_latched: bool = False
        self.trip_reasons: List[str] = []

    def evaluate_step(
        self, ax: float, ay: float, az: float, temp_c: float, requested_duty: float
    ) -> Dict[str, Any]:
        g_norm = math.sqrt(ax * ax + ay * ay + az * az) / 9.80665
        if g_norm > self.max_g_spike:
            self.estop_latched = True
            self.trip_reasons.append(f"impact_spike:{g_norm:.2f}g")
        if g_norm < self.min_freefall_g:
            self.estop_latched = True
            self.trip_reasons.append(f"freefall_detected:{g_norm:.2f}g")
        if float(temp_c) >= self.max_temp_c:
            self.estop_latched = True
            self.trip_reasons.append(f"thermal_limit:{temp_c:.1f}C")

        safe_duty = 0.0 if self.estop_latched else max(0.0, min(1.0, float(requested_duty)))
        return {
            "g_norm": round(g_norm, 3),
            "estop_latched": self.estop_latched,
            "safe_motor_duty": round(safe_duty, 3),
            "trip_reasons": list(self.trip_reasons),
        }

    def reset_latch(self, operator_ack: bool = False) -> bool:
        if not operator_ack:
            return False
        self.estop_latched = False
        self.trip_reasons.clear()
        return True
