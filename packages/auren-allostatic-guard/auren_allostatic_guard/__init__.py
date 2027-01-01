import glob
import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Optional

@dataclass
class AllostaticSnapshot:
    thermal_pressure: float
    battery_pressure: float
    cpu_temp_c: float
    battery_pct: float

    @property
    def urgency(self) -> float:
        return round(min(1.0, max(0.0, max(self.thermal_pressure, self.battery_pressure))), 4)

    @property
    def mode(self) -> str:
        u = self.urgency
        if u >= 0.72:
            return "survival_conserve"
        if u >= 0.42:
            return "throttle_depth"
        return "optimal_expansion"

class AllostaticGuard:
    def __init__(self, fast_model: str = "llama3.2:1b", logic_model: str = "qwen2.5-coder:3b"):
        self.fast_model = fast_model
        self.logic_model = logic_model

    def sense(self, override_thermal: Optional[float] = None) -> AllostaticSnapshot:
        max_temp = 0.0
        for path in glob.glob("/sys/class/thermal/thermal_zone*/temp")[:12]:
            try:
                raw = float(open(path, "r").read().strip())
                c = raw / 1000.0 if raw > 200 else raw
                if 15.0 <= c <= 115.0 and c > max_temp:
                    max_temp = c
            except Exception:
                pass

        if override_thermal is not None:
            thermal = float(override_thermal)
        else:
            tp = max(0.0, (max_temp - 38.0) / 32.0) if max_temp > 0 else 0.0
            try:
                l1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else (
                    float(open("/proc/loadavg", "r").read().split()[0]) if os.path.exists("/proc/loadavg") else 0.0
                )
                lp = l1 / max(1.0, float(os.cpu_count() or 4))
            except Exception:
                lp = 0.0
            thermal = max(tp, lp)

        bat = 100.0
        if os.path.exists("/sys/class/power_supply/battery/capacity"):
            try:
                bat = float(open("/sys/class/power_supply/battery/capacity", "r").read().strip())
            except Exception:
                pass
        bp = max(0.0, (30.0 - bat) / 25.0) if bat < 30.0 else 0.0
        return AllostaticSnapshot(
            thermal_pressure=min(1.0, max(0.0, thermal)),
            battery_pressure=min(1.0, max(0.0, bp)),
            cpu_temp_c=max_temp,
            battery_pct=bat,
        )

    def route(self, task_complexity: float = 0.5, override_thermal: Optional[float] = None) -> Dict[str, Any]:
        snap = self.sense(override_thermal=override_thermal)
        if snap.mode == "survival_conserve":
            return {"mode": snap.mode, "urgency": snap.urgency, "model": self.fast_model, "max_tokens": 256}
        if snap.mode == "throttle_depth":
            use_logic = task_complexity >= 0.8
            return {"mode": snap.mode, "urgency": snap.urgency, "model": self.logic_model if use_logic else self.fast_model, "max_tokens": 512}
        return {"mode": snap.mode, "urgency": snap.urgency, "model": self.logic_model if task_complexity >= 0.45 else self.fast_model, "max_tokens": 1024}

class MerklePatchGuard:
    @staticmethod
    def file_digest(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @classmethod
    def apply_guarded(cls, target_file: str, new_content: str, verify_fn: Optional[Callable[[], bool]] = None) -> Dict[str, Any]:
        target = Path(target_file)
        if not target.exists():
            return {"applied": False, "reason": "target_missing"}
        pre_hash = cls.file_digest(target)
        backup = target.read_bytes()
        try:
            target.write_text(new_content, encoding="utf-8")
            compile(new_content, str(target), "exec")
            if callable(verify_fn) and not verify_fn():
                raise RuntimeError("verify_fn_failed")
            return {"applied": True, "pre_hash": pre_hash, "post_hash": cls.file_digest(target)}
        except Exception as exc:
            target.write_bytes(backup)
            return {"applied": False, "rolled_back": True, "reason": str(exc), "restored_hash": cls.file_digest(target)}
