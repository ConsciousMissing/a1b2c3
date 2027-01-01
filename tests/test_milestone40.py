"""Milestone 40 Continuity Self-Journal & Autonomous Stream tests."""
from __future__ import annotations

import io
import json
import os
import tempfile
from core.m40_continuity_journal import ContinuitySelfJournal
from core.m40_autonomous_stream import AutonomousCognitiveStream
from auren_unified import UnifiedAurenSystem
from core.persistent_self_model import PersistentSelfModel
from core.event_bus import EventBus
from core.volume3_metacognition import GlobalWorkspaceBroadcast
import termux_hud


def test_m40_continuity_journal_hash_chain_and_checkpoint():
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        j1 = ContinuitySelfJournal(db_path=db_path)
        e1 = j1.log_event("boot", "AUREN initialized", {"version": "0.40.0"}, ts=1000.0)
        e2 = j1.log_event("thought", "Reflecting on homeostatic balance", {"psi": 0.84}, ts=1001.0)
        assert e2["prev_hash"] == e1["entry_hash"]
        assert j1.verify_chain()["valid"] is True

        stream1 = AutonomousCognitiveStream(journal=j1)
        out1 = stream1.step_tick(psi=0.85, focus_module="self_model", reflection_note="First continuous tick")
        assert out1["tick"] == 1

        j2 = ContinuitySelfJournal(db_path=db_path)
        stream2 = AutonomousCognitiveStream(journal=j2)
        out2 = stream2.step_tick(psi=0.85, focus_module="vision", reflection_note="Resumed after restart")
        assert out2["tick"] == 2
        assert j2.verify_chain()["valid"] is True
        assert j2.verify_chain()["count"] == 4
    finally:
        for suffix in ("", "-wal", "-shm"):
            if os.path.exists(db_path + suffix):
                os.remove(db_path + suffix)


def test_m40_workspace_auto_journaling_and_hud_routes():
    fd_sm, sm_path = tempfile.mkstemp(suffix=".db")
    os.close(fd_sm)
    fd_j, j_path = tempfile.mkstemp(suffix=".db")
    os.close(fd_j)
    try:
        app = UnifiedAurenSystem.__new__(UnifiedAurenSystem)
        app.gwt = GlobalWorkspaceBroadcast()
        app.self_model = PersistentSelfModel(sm_path)
        app.bus = EventBus()
        app.m40_journal = ContinuitySelfJournal(db_path=j_path)

        ws = app._broadcast_workspace("Who are you?", [], [], {"camera_active": False})
        assert ws["journal_seq"] == 1
        assert "structural_consciousness" in ws
        assert app.m40_journal.verify_chain()["valid"] is True

        code, ctype, body = termux_hud.handle_m28_http_get("/api/v40/journal?limit=5")
        assert code == 200
        assert "application/json" in ctype
        data = json.loads(body.decode("utf-8"))
        assert data["chain"]["valid"] is True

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

        h = DummyHandler("/api/v40/stream", {"psi": 0.88, "focus_module": "self_model"})
        h.do_POST()
        assert sent["code"] == 200
        assert sent["obj"]["phase"] == "wake_deliberate"
    finally:
        for base in (sm_path, j_path):
            for suffix in ("", "-wal", "-shm"):
                if os.path.exists(base + suffix):
                    os.remove(base + suffix)
