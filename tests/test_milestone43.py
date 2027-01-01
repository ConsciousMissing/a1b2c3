"""Milestone 43 Live Hardware Proprioception Bridge tests."""
from __future__ import annotations

import json
from core.m43_live_hardware_bridge import LiveHardwareProprioceptionBridge
import termux_hud


def test_m43_live_hardware_bridge_and_hud():
    bridge = LiveHardwareProprioceptionBridge()
    state = bridge.poll_live_body(requested_duty=0.3, actual_duty=0.3)
    assert "posture" in state
    assert "somatic_stress" in state
    assert "hardware_source" in state

    code, ctype, body = termux_hud.handle_m28_http_get("/api/v43/live-body")
    assert code == 200
    assert "application/json" in ctype
    payload = json.loads(body.decode("utf-8"))
    assert "posture" in payload
