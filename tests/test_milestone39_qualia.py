"""Milestone 39 Structural Consciousness, Counterfactual Sim, Attested Mesh & Verifier tests."""
from __future__ import annotations

import io
import json
from core.m39_qualia_telemetry import PhenomenalStructuralAuditor
from core.m39_counterfactual_sim import CounterfactualHorizonSimulator
from core.m39_attested_mesh import AttestedCognitiveMesh
from core.m39_policy_verifier import FormalPolicyVerifier
import termux_hud

def test_m39_qualia_structural_auditor_and_ablation():
    auditor = PhenomenalStructuralAuditor()
    full = auditor.audit_state(psi=0.85, free_energy=0.15, workspace_salience=0.85, third_eye_coherent=True)
    assert full["structural_consciousness_index"] >= 0.70
    assert full["ignition_regime"] == "high_functional_integration"

    probe = auditor.run_ablation_probe({"psi": 0.85, "free_energy": 0.15, "workspace_salience": 0.85})
    assert probe["baseline_sci"] == full["structural_consciousness_index"]
    assert all(delta > 0 for delta in probe["organ_ablation_deltas"].values())

def test_m39_counterfactual_horizon_simulator():
    sim = CounterfactualHorizonSimulator(max_temp_c=45.0, min_battery_pct=20.0)
    res = sim.simulate_branches(
        {"temp_c": 38.0, "battery_pct": 50.0},
        [
            {"name": "overclock_burst", "delta_temp_per_step": 2.5, "delta_battery_per_step": -2.0, "reward_per_step": 5.0},
            {"name": "steady_cruise", "delta_temp_per_step": 0.3, "delta_battery_per_step": -1.0, "reward_per_step": 2.0},
        ],
        horizon_steps=4,
    )
    assert res["selected_action"] == "steady_cruise"
    assert res["pruned_branch_count"] == 1
    assert res["safe_branch_count"] == 1

def test_m39_attested_mesh_and_policy_verifier():
    mesh = AttestedCognitiveMesh(expected_digest="abc123sha256")
    root = mesh.compute_state_root({"psi": 0.85, "milestone": 39})
    ok = mesh.attest_peer("mac-studio", "abc123sha256", root)
    assert ok["attested"] is True
    bad = mesh.attest_peer("rogue-node", "tampered999", root)
    assert bad["attested"] is False
    assert ok["trusted_peer_count"] == 1

    verifier = FormalPolicyVerifier()
    good_cert = verifier.verify_policy({"arm_actuators": True, "estop_latched": False, "temp_c": 32.0})
    assert good_cert["approved"] is True
    assert len(good_cert["certificate_sha256"]) == 64

    bad_cert = verifier.verify_policy({"arm_actuators": True, "estop_latched": True, "bypass_operator_ack": True})
    assert bad_cert["approved"] is False
    assert len(bad_cert["violations"]) == 2

def test_m39_hud_endpoints():
    code, ctype, body = termux_hud.handle_m28_http_get("/api/v39/qualia-telemetry?psi=0.88&free_energy=0.12")
    assert code == 200
    assert "application/json" in ctype
    payload = json.loads(body.decode("utf-8"))
    assert payload["ignition_regime"] == "high_functional_integration"

    sent = {}

    class DummyHandler(termux_hud.Handler):
        def __init__(self, path: str, payload_obj: dict):
            raw = json.dumps(payload_obj).encode("utf-8")
            self.path = path
            self.headers = {"Content-Length": str(len(raw))}
            self.rfile = io.BytesIO(raw)

        def _send(self, code: int, obj: dict):
            sent["code"] = code
            sent["obj"] = obj

    h = DummyHandler("/api/v39/simulate", {"horizon_steps": 3})
    h.do_POST()
    assert sent["code"] == 200
    assert sent["obj"]["selected_action"] == "nominal_step"
