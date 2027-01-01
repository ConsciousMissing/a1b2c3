"""Milestone 43: Live Android Termux & Workstation Hardware Sensor Bridge."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional
from core.m42_embodied_proprioception import EmbodiedProprioceptionEngine


class LiveHardwareProprioceptionBridge:
    """Polls real device battery, thermal, and IMU sensors and feeds EmbodiedProprioceptionEngine."""

    def __init__(self, body_engine: Optional[EmbodiedProprioceptionEngine] = None) -> None:
        self.body_engine = body_engine or EmbodiedProprioceptionEngine()

    @staticmethod
    def _read_battery_and_temp() -> Dict[str, float]:
        battery_pct = 90.0
        temp_c = 30.0

        if shutil.which("termux-battery-status"):
            try:
                out = subprocess.check_output(["termux-battery-status"], timeout=3, text=True)
                data = json.loads(out)
                if "percentage" in data:
                    battery_pct = float(data["percentage"])
                if "temperature" in data:
                    temp_c = float(data["temperature"])
                return {"battery_pct": battery_pct, "temp_c": temp_c}
            except Exception:
                pass

        # Linux / Android sysfs thermal fallback
        thermal_root = Path("/sys/class/thermal")
        if thermal_root.exists():
            for zone in sorted(thermal_root.glob("thermal_zone*/temp")):
                try:
                    raw = float(zone.read_text().strip())
                    c = raw / 1000.0 if raw > 200 else raw
                    if 10.0 <= c <= 110.0:
                        temp_c = round(c, 2)
                        break
                except Exception:
                    continue

        return {"battery_pct": battery_pct, "temp_c": temp_c}

    @staticmethod
    def _read_imu_accel() -> Dict[str, float]:
        ax, ay, az = 0.0, 0.0, 9.80665
        if shutil.which("termux-sensor"):
            try:
                out = subprocess.check_output(
                    ["termux-sensor", "-s", "Accelerometer", "-n", "1"],
                    timeout=3,
                    text=True,
                )
                data = json.loads(out)
                for key, val in data.items():
                    if "accel" in key.lower() and isinstance(val, dict):
                        vals = val.get("values") or []
                        if len(vals) >= 3:
                            ax, ay, az = float(vals[0]), float(vals[1]), float(vals[2])
                            break
            except Exception:
                pass
        return {"ax": ax, "ay": ay, "az": az}

    def poll_live_body(self, requested_duty: float = 0.0, actual_duty: float = 0.0) -> Dict[str, Any]:
        vitals = self._read_battery_and_temp()
        imu = self._read_imu_accel()
        body_state = self.body_engine.sense_body(
            ax=imu["ax"],
            ay=imu["ay"],
            az=imu["az"],
            temp_c=vitals["temp_c"],
            battery_pct=vitals["battery_pct"],
            requested_duty=requested_duty,
            actual_duty=actual_duty,
        )
        body_state["hardware_source"] = (
            "termux_api" if shutil.which("termux-battery-status") else "sysfs_or_nominal_fallback"
        )
        return body_state
