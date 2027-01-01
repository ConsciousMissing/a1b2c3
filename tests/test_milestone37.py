"""Milestone 37 unit and HUD integration tests."""
from __future__ import annotations

import io
import json
from core.m37_sensor_fusion import SensorFusionSafetyWatchdog
from core.m37_goal_scheduler import AllostaticGoalScheduler
from core.m37_memory_compactor import EpisodicMemoryCompactor
from core.m37_telemetry_exporter import OpenMetricsTelemetryExporter
import termux_hud


def test_m37_sensor_fusion_watchdog_nominal_trip_and_reset():
    wd = SensorFusionSafetyWatchdog(max_g_spike=3.2, max_temp_c=48.0, min_freefall_g=0.25)

    # Nominal 1g operation
    res = wd.evaluate_step(ax=0.0, ay=0.0, az=9.80665, temp_c=32.0, requested_duty=0.75)
    assert res["estop_latched"] is False
    assert res["safe_motor_duty"] == 0.75
    assert res["trip_reasons"] == []

    # High-G impact spike latches e-stop and zeroes duty
    res = wd.evaluate_step(ax=0.0, ay=0.0, az=40.0, temp_c=32.0, requested_duty=0.75)
    assert res["estop_latched"] is True
    assert res["safe_motor_duty"] == 0.0
    assert any(r.startswith("impact_spike:") for r in res["trip_reasons"])

    # Unacknowledged reset stays latched
    assert wd.reset_latch(operator_ack=False) is False
    assert wd.estop_latched is True

    # Operator-acknowledged reset clears latch
    assert wd.reset_latch(operator_ack=True) is True
    assert wd.estop_latched is False
    assert wd.trip_reasons == []

    # Freefall detection trips latch
    res = wd.evaluate_step(ax=0.0, ay=0.0, az=0.5, temp_c=32.0, requested_duty=0.5)
    assert res["estop_latched"] is True
    assert any(r.startswith("freefall_detected:") for r in res["trip_reasons"])

    wd.reset_latch(operator_ack=True)

    # Thermal limit trips latch
    res = wd.evaluate_step(ax=0.0, ay=0.0, az=9.80665, temp_c=49.5, requested_duty=0.5)
    assert res["estop_latched"] is True
    assert any(r.startswith("thermal_limit:") for r in res["trip_reasons"])


def test_m37_allostatic_goal_scheduler():
    sched = AllostaticGoalScheduler()
    sched.enqueue("low", "Background index", priority=10, min_psi=0.3, min_battery_pct=15.0)
    sched.enqueue("high", "Heavy 3D scan", priority=90, min_psi=0.75, min_battery_pct=50.0, max_temp_c=40.0)

    # Low battery/psi skips high-requirement goal and picks eligible lower-priority goal
    picked = sched.select_next(psi=0.5, battery_pct=30.0, temp_c=32.0, estop_latched=False)
    assert picked is not None
    assert picked.goal_id == "low"
    assert picked.status == "active"

    # E-stop blocks any goal selection
    assert sched.select_next(psi=0.95, battery_pct=95.0, temp_c=25.0, estop_latched=True) is None

    # Healthy vitals select high-priority goal
    picked_high = sched.select_next(psi=0.9, battery_pct=90.0, temp_c=30.0, estop_latched=False)
    assert picked_high is not None
    assert picked_high.goal_id == "high"
    assert sched.complete("high") is True
    assert picked_high.status == "completed"


def test_m37_episodic_memory_compactor():
    compactor = EpisodicMemoryCompactor(max_entries=2)
    entries = [
        {"summary": "Low noise event", "salience": 0.1},
        {"summary": "Calibrated IMU baseline", "salience": 0.8},
        {"summary": "calibrated imu baseline", "salience": 0.9},  # duplicate
        {"summary": "Docked at charging pad", "salience": 0.95},
        {"summary": "Completed patrol loop", "salience": 0.6},
    ]
    out = compactor.compact(entries, min_salience=0.3)
    assert out["retained_count"] == 2
    assert out["dropped_count"] == 3
    assert [e["summary"] for e in out["retained"]] == [
        "Docked at charging pad",
        "Calibrated IMU baseline",
    ]


def test_m37_openmetrics_telemetry_exporter():
    exporter = OpenMetricsTelemetryExporter(namespace="auren")
    text = exporter.render_prometheus({
        "psi": 0.82,
        "temp_c": 31.5,
        "estop_latched": False,
        "ignored_str": "skip_me",
    })
    assert "# TYPE auren_psi gauge" in text
    assert "auren_psi 0.82" in text
    assert "auren_temp_c 31.5" in text
    assert "auren_estop_latched 0" in text
    assert "ignored_str" not in text


def test_m37_termux_hud_routes():
    status, content_type, body = termux_hud.handle_m28_http_get("/api/v37/metrics")
    assert status == 200
    assert "text/plain" in content_type
    decoded = body.decode("utf-8")
    assert "auren_psi 0.82" in decoded
    assert "auren_estop_latched" in decoded

    # Exercise POST /api/v37/watchdog via Handler instance without binding a socket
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

    # Trip watchdog via POST
    h_trip = DummyHandler("/api/v37/watchdog", {"az": 50.0, "requested_duty": 0.8})
    h_trip.do_POST()
    assert sent["code"] == 200
    assert sent["obj"]["estop_latched"] is True
    assert sent["obj"]["safe_motor_duty"] == 0.0

    # Reset watchdog via POST
    h_reset = DummyHandler(
        "/api/v37/watchdog",
        {"reset": True, "operator_ack": True, "az": 9.80665, "requested_duty": 0.6},
    )
    h_reset.do_POST()
    assert sent["code"] == 200
    assert sent["obj"]["estop_latched"] is False
    assert sent["obj"]["safe_motor_duty"] == 0.6
