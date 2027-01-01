import os, statistics, sys, time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from core.bridges.custom_formula import AllostaticState, compute_allostatic_drive

s = AllostaticState(0.0, 1.0, 0.15)
ts, regs, buds = [], {"nominal_explore": 0, "allostatic_preempt": 0}, []
for i in range(10000):
    p = i / 9999.0
    b, th = max(0.05, 1.0 - 0.85 * p), min(0.98, 0.15 + 0.80 * (p ** 1.4))
    t0 = time.perf_counter_ns()
    psi, reg, s = compute_allostatic_drive(p * 5400.0, 0.54, b, th, 0.75, s)
    ts.append((time.perf_counter_ns() - t0) / 1000.0)
    regs[reg] += 1
    buds.append(2048 if reg == "nominal_explore" else max(128, int(2048 * max(psi, 0.0) / 0.45)))
print(f"Mean: {statistics.mean(ts):.2f} us/tick | P99: {sorted(ts)[9900]:.2f} us/tick", file=sys.stderr)
print(f"Regimes: {regs} | Budget: {buds[0], buds[-1]} tok | Fatigue: {s.fatigue:.3f}", file=sys.stderr)
