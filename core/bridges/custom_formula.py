from dataclasses import dataclass
import math, time

class AllostaticWaveKernel:
    def __init__(self, lam=0.02, alpha=0.45, beta=0.35):
        self.lam, self.alpha, self.beta = lam, alpha, beta
        self.fatigue = 0.0
        self.prev_t = time.time()
        self.prev_temp = None

    def evaluate(self, pct: float, temp: float, plugged: bool, now: float | None = None) -> dict:
        now = time.time() if now is None else float(now)
        dt = max(1e-3, now - self.prev_t)
        dtemp = 0.0 if self.prev_temp is None else (temp - self.prev_temp) / dt
        self.prev_t, self.prev_temp = now, temp
        B = max(0.0, min(1.0, pct / 100.0))
        T = max(0.0, min(1.0, (temp - 25.0) / 25.0))
        self.fatigue = self.fatigue * math.exp(-self.lam * dt) + ((1.0 - B)**2 + max(0.0, dtemp)) * min(dt, 5.0) * 0.05
        omega = 2.0 * math.pi / 5400.0
        A = max(0.05, min(2.0, 0.65 + 0.35 * math.sin(omega * now) - 0.6 * dtemp))
        gain = A * math.exp(1.0 - A)
        psi = gain * math.cos(0.5 * math.pi * T) - self.alpha * self.fatigue + (self.beta * math.sin(0.5 * omega * now)**2 if plugged else 0.0)
        if plugged and psi < 0.30: self.fatigue *= 0.5
        state = "survival_conserve" if (not plugged and psi < 0.15) else ("balanced_throttle" if psi < 0.45 else "nominal_explore")
        fps = max(2, int(round(30.0 * max(0.06, min(1.0, math.sin(0.5 * math.pi * max(0.0, min(1.0, psi))))))))
        return {"psi": round(psi, 4), "arousal": round(A, 3), "gain": round(gain, 3), "adenosine": round(self.fatigue, 4), "dT_dt": round(dtemp, 4), "state": state, "slam_fps": fps, "max_motor_duty": round(max(0.35, min(1.0, psi + 0.3)), 2), "offload_required": state == "survival_conserve"}


OMEGA_ULTRADIAN = 2.0 * math.pi / 5400.0  # 90-minute cognitive cycle (rad/s)


@dataclass
class AllostaticState:
    fatigue: float = 0.0
    last_battery: float = 1.0
    last_thermal: float = 0.0


def compute_allostatic_drive(
    t: float,
    dt: float,
    battery: float,
    thermal: float,
    curiosity: float = 0.5,
    state: AllostaticState | None = None,
    lam: float = 0.002,
    alpha: float = 0.35,
    beta: float = 0.25,
    gamma: float = 0.5,
) -> tuple[float, str, AllostaticState]:
    """O(1) closed-form Unified Allostatic Drive (Psi)."""
    if state is None:
        state = AllostaticState(last_battery=battery, last_thermal=thermal)

    safe_dt = max(dt, 1e-6)
    b = min(max(battery, 0.0), 1.0)
    th = min(max(thermal, 0.0), 1.0)
    c = min(max(curiosity, 0.0), 1.0)

    dB_dt = (b - state.last_battery) / safe_dt
    dT_dt = (th - state.last_thermal) / safe_dt

    # 1. Exact O(1) leaky integration for Adenosine Fatigue F(t)
    decay = math.exp(-lam * safe_dt)
    drive_in = (1.0 - b) ** 2 + max(0.0, dT_dt)
    fatigue = decay * state.fatigue + ((1.0 - decay) / lam) * drive_in

    # 2. Yerkes-Dodson Neuromodulatory Gain G(A) with -pi/2 boot ramp
    raw_a = 0.65 + 0.35 * math.sin(OMEGA_ULTRADIAN * t - 0.5 * math.pi) + gamma * max(0.0, -dB_dt)
    arousal = min(max(raw_a, 0.05), 1.85)
    gain = arousal * math.exp(1.0 - arousal)

    # 3. Unified Allostatic Drive Psi(t) with thermal-quadrature curiosity damping
    thermal_cos = math.cos(0.5 * math.pi * th)
    psi = (gain + beta * c) * thermal_cos - alpha * fatigue

    regime = "nominal_explore" if psi > 0.45 else "allostatic_preempt"
    next_state = AllostaticState(fatigue=fatigue, last_battery=b, last_thermal=th)
    return psi, regime, next_state
