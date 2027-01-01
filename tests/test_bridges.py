import unittest
from core import AurenBridgeHub, format_bridge_status
from core.bridges.custom_formula import AllostaticWaveKernel

class TestBridges(unittest.TestCase):
    def test_psi(self):
        k = AllostaticWaveKernel()
        c = k.evaluate(95.0, 29.0, False)
        s = k.evaluate(15.0, 45.0, False)
        self.assertEqual(c["state"], "nominal_explore")
        self.assertLess(s["psi"], c["psi"])

if __name__ == "__main__": unittest.main()


def test_unified_allostatic_drive_regimes():
    from core.bridges.custom_formula import AllostaticState, compute_allostatic_drive

    # 1. Cool thermals, full battery, peak ultradian phase -> nominal_explore (Psi > 0.45)
    psi_peak, regime_peak, state = compute_allostatic_drive(
        t=2700.0, dt=1.0, battery=1.0, thermal=0.1, curiosity=0.8
    )
    assert psi_peak > 0.45
    assert regime_peak == "nominal_explore"

    # 2. High thermal load -> cosine quadrature attenuates drive into allostatic_preempt
    psi_hot, regime_hot, _ = compute_allostatic_drive(
        t=2700.0, dt=1.0, battery=1.0, thermal=0.95, curiosity=1.0, state=state
    )
    assert psi_hot <= 0.45
    assert regime_hot == "allostatic_preempt"

    # 3. Sustained low battery & heating velocity -> leaky adenosine fatigue builds up
    s = AllostaticState(fatigue=0.0, last_battery=0.2, last_thermal=0.2)
    for step in range(1, 20):
        psi_tired, regime_tired, s = compute_allostatic_drive(
            t=float(step * 60), dt=60.0, battery=0.1, thermal=0.6, curiosity=0.5, state=s
        )
    assert s.fatigue > 1.0
    assert regime_tired == "allostatic_preempt"
