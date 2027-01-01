import ctypes
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


class RealityStateC(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_double),
        ("y", ctypes.c_double),
        ("theta", ctypes.c_double),
        ("vx", ctypes.c_double),
        ("omega", ctypes.c_double),
        ("pitch_deg", ctypes.c_double),
        ("roll_deg", ctypes.c_double),
        ("arousal", ctypes.c_double),
        ("estop_active", ctypes.c_bool),
        ("tick_count", ctypes.c_uint64),
    ]


class NCCBridge:
    def __init__(self, so_path: str = "core/libauren_ncc.so", hz: float = 20.0):
        lib_file = Path(so_path).resolve()
        self.lib = ctypes.CDLL(str(lib_file))
        self.lib.ncc_create.argtypes = [ctypes.c_double]
        self.lib.ncc_create.restype = ctypes.c_void_p
        self.lib.ncc_start.argtypes = [ctypes.c_void_p]
        self.lib.ncc_stop.argtypes = [ctypes.c_void_p]
        self.lib.ncc_ingest.argtypes = [
            ctypes.c_void_p, ctypes.c_double, ctypes.c_double,
            ctypes.c_double, ctypes.c_double, ctypes.c_bool
        ]
        self.lib.ncc_snapshot.argtypes = [ctypes.c_void_p]
        self.lib.ncc_snapshot.restype = RealityStateC
        self.handle = self.lib.ncc_create(hz)

    def start(self):
        self.lib.ncc_start(self.handle)

    def stop(self):
        self.lib.ncc_stop(self.handle)

    def ingest(self, vx: float, omega: float, pitch: float, roll: float, estop: bool = False):
        self.lib.ncc_ingest(self.handle, vx, omega, pitch, roll, estop)

    def snapshot(self) -> RealityStateC:
        return self.lib.ncc_snapshot(self.handle)


@dataclass
class WorkspaceSignal:
    source: str
    content: str
    predicted_value: float
    observed_value: float
    precision: float = 1.0
    is_safety: bool = False
    timestamp: float = field(default_factory=time.time)

    @property
    def prediction_error(self) -> float:
        return abs(self.observed_value - self.predicted_value)


class ActiveInferenceWorkspace:
    def __init__(self, surprise_threshold: float = 0.15):
        self.surprise_threshold = surprise_threshold
        self.priors: Dict[str, float] = {}
        self.calibration_error: Dict[str, float] = {}

    def record_outcome(self, source: str, predicted_conf: float, actual_success: float):
        err = abs(predicted_conf - actual_success)
        prev = self.calibration_error.get(source, 0.1)
        self.calibration_error[source] = 0.8 * prev + 0.2 * err

    def broadcast(self, signals: List[WorkspaceSignal]) -> Optional[WorkspaceSignal]:
        winner = None
        best_score = -1.0
        for sig in signals:
            if sig.source in self.priors:
                sig.predicted_value = self.priors[sig.source]
            eff_prec = sig.precision / (1.0 + self.calibration_error.get(sig.source, 0.0))
            score = float("inf") if sig.is_safety else eff_prec * (sig.prediction_error ** 2)
            if score > best_score:
                best_score = score
                winner = sig
            prior = self.priors.get(sig.source, sig.observed_value)
            self.priors[sig.source] = 0.8 * prior + 0.2 * sig.observed_value
        if winner and (winner.is_safety or best_score >= self.surprise_threshold):
            return winner
        return None


if __name__ == "__main__":
    ncc = NCCBridge()
    ncc.start()
    ncc.ingest(0.4, 0.05, 1.5, 0.0, False)
    time.sleep(0.2)
    st = ncc.snapshot()
    ws = ActiveInferenceWorkspace(surprise_threshold=0.1)
    win = ws.broadcast([
        WorkspaceSignal("ncc_arousal", "Elevated motion surprise", 0.2, st.arousal, precision=1.5),
        WorkspaceSignal("idle_chat", "No user prompt", 0.1, 0.12, precision=0.8),
    ])
    print(f"NCC Ticks: {st.tick_count} | Pose: ({st.x:.3f}, {st.y:.3f}) | Winner: {win.source if win else 'None'}")
    ncc.stop()
