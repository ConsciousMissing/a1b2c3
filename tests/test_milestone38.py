"""Milestone 38 ('Third-Eye' Cybernetics) unit and HUD tests."""
from __future__ import annotations

import io
import json
from core.m38_active_inference import ActiveInferenceEngine
from core.m38_third_eye_observer import ThirdEyeMetaObserver
from core.m38_swarm_consensus import ByzantineSwarmQuorum
import termux_hud


def test_m38_active_inference_surprise_and_belief_update():
    eng = ActiveInferenceEngine(surprise_threshold=0.45)

    # Low prediction error -> pragmatic exploitation
    res_calm = eng.infer_step({"temp_c": 30.2, "g_norm": 1.01})
    assert res_calm["surprise_exceeded"] is False
    assert res_calm["policy"] == "pragmatic_exploit"

    # Large unexpected spike -> high free energy & epistemic sampling
    res_spike = eng.infer_step({"temp_c": 46.0, "g_norm": 2.9})
    assert res_spike["surprise_exceeded"] is True
    assert res_spike["policy"] == "epistemic_sample"
    assert res_spike["updated_beliefs"]["temp_c"] > 30.2


def test_m38_third_eye_meta_observer_detects_fixation():
    eye = ThirdEyeMetaObserver(window_size=6, fixation_threshold=0.75)
    for _ in range(3):
        out = eye.observe_workspace("dialogue", salience=0.8)
    assert out["anomalies"] == []

    # 4th consecutive identical focus hits 4/4 = 1.0 >= 0.75 fixation threshold
    out_fix = eye.observe_workspace("dialogue", salience=0.8)
    assert any(a.startswith("cognitive_fixation:dialogue") for a in out_fix["anomalies"])
    assert out_fix["meta_intervention"] == "inject_novelty_interrupt"
    assert out_fix["self_reflective_state"] == "alert_reorienting"


def test_m38_byzantine_swarm_quorum():
    quorum = ByzantineSwarmQuorum(shared_secret="test-secret-key")
    votes = {
        "mac-node": {"vote": True, "signature": quorum.sign_vote("mac-node", "estop-override", True)},
        "android-node": {"vote": True, "signature": quorum.sign_vote("android-node", "estop-override", True)},
        "rogue-node": {"vote": False, "signature": "forged-bad-signature"},
    }
    res = quorum.tally("estop-override", votes, min_quorum=2)
    assert res["quorum_met"] is True
    assert res["accepted"] is True
    assert res["valid_yes"] == 2
    assert res["rejected_nodes"] == ["rogue-node"]


def test_m38_termux_hud_endpoints():
    code, ctype, body = termux_hud.handle_m28_http_get("/api/v38/third-eye?focus=vision&salience=0.85")
    assert code == 200
    assert "application/json" in ctype
    data = json.loads(body.decode("utf-8"))
    assert data["observed_focus"] == "vision"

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

    h = DummyHandler("/api/v38/active-inference", {"observations": {"temp_c": 48.0, "g_norm": 3.1}})
    h.do_POST()
    assert sent["code"] == 200
    assert sent["obj"]["policy"] == "epistemic_sample"


def test_m38_unified_workspace_integration():
    import os
    import tempfile
    from auren_unified import UnifiedAurenSystem
    from core.persistent_self_model import PersistentSelfModel
    from core.event_bus import EventBus
    from core.volume3_metacognition import GlobalWorkspaceBroadcast

    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        app = UnifiedAurenSystem.__new__(UnifiedAurenSystem)
        app.gwt = GlobalWorkspaceBroadcast()
        app.self_model = PersistentSelfModel(db_path)
        app.bus = EventBus()

        ws = app._broadcast_workspace("Who are you?", [], [], {"camera_active": False})
        assert "third_eye" in ws
        assert ws["third_eye"]["observed_focus"] == "self_model"
        assert "active_inference" in ws
        assert "free_energy" in ws["active_inference"]
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)
