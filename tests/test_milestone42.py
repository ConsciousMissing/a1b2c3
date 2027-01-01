"""Milestone 42 Embodied Proprioception, Autobiographical Calibration & Agency Benchmark tests."""
from __future__ import annotations

import io
import json
import os
import tempfile
from core.m40_continuity_journal import ContinuitySelfJournal
from core.m42_embodied_proprioception import EmbodiedProprioceptionEngine
from core.m42_autobiographical_calibration import AutobiographicalCalibrationAuditor
from core.m42_embodied_agency_bench import EmbodiedAgencyBenchmark
import termux_hud


def test_m42_embodied_proprioception_and_journal_logging():
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        journal = ContinuitySelfJournal(db_path=db_path)
        body = EmbodiedProprioceptionEngine(journal=journal)

        grounded = body.sense_body(ax=0.0, ay=0.0, az=9.80665, temp_c=30.0, battery_pct=92.0, requested_duty=0.5, actual_duty=0.5)
        assert grounded["posture"] == "upright_grounded"
        assert grounded["sensorimotor_agency"] == 1.0
        assert grounded["safety_envelope"]["estop_latched"] is False

        impact = body.sense_body(ax=0.0, ay=0.0, az=45.0, temp_c=31.0, battery_pct=91.0, requested_duty=0.8, actual_duty=0.0)
        assert impact["posture"] == "estop_protected_halt"
        assert impact["safety_envelope"]["estop_latched"] is True
        assert journal.verify_chain()["count"] == 2
        assert journal.verify_chain()["valid"] is True
    finally:
        for suffix in ("", "-wal", "-shm"):
            if os.path.exists(db_path + suffix):
                os.remove(db_path + suffix)


def test_m42_autobiographical_calibration_bench_and_hud_routes():
    aud = AutobiographicalCalibrationAuditor()
    aud.record_outcome("navigation", 0.9, True)
    aud.record_outcome("navigation", 0.9, False)
    summary = aud.summarize_autobiography()
    assert summary["total_episodes"] == 2
    assert summary["confidence_multiplier"] < 1.0

    bench = EmbodiedAgencyBenchmark().run_full_battery()
    assert bench["all_passed"] is True
    assert bench["benchmark_score"] == 1.0

    code, ctype, body = termux_hud.handle_m28_http_get("/api/v42/bench")
    assert code == 200
    assert "application/json" in ctype
    assert json.loads(body.decode("utf-8"))["all_passed"] is True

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

    h = DummyHandler("/api/v42/body-schema", {"az": 9.80665, "requested_duty": 0.4, "actual_duty": 0.4})
    h.do_POST()
    assert sent["code"] == 200
    assert sent["obj"]["posture"] == "upright_grounded"
