import json, subprocess
from typing import Dict, Any
from .custom_formula import AllostaticWaveKernel

class RoboticsTelemetryBridge:
    def __init__(self):
        self.kernel = AllostaticWaveKernel()

    def read_termux_battery(self) -> Dict[str, Any]:
        try:
            out = subprocess.check_output(["termux-battery-status"], timeout=3)
            return json.loads(out.decode("utf-8"))
        except Exception:
            return {"percentage": 100, "status": "UNKNOWN", "temperature": 30.0}

    def compute_actuator_budget(self) -> Dict[str, Any]:
        bat = self.read_termux_battery()
        plugged = bat.get("status") in ("CHARGING", "FULL")
        return self.kernel.evaluate(bat.get("percentage", 100), bat.get("temperature", 30.0), plugged)
