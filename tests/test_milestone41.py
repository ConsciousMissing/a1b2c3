"""Milestone 41 CRDT Journal Sync, Dream Consolidation & Continuity Daemon tests."""
from __future__ import annotations

import io
import json
from pathlib import Path
from core.m41_crdt_journal_sync import CRDTJournalSynchronizer
from core.m41_dream_consolidator import DreamConsolidationEngine
import termux_hud

def test_m41_crdt_journal_sync_and_dream_consolidation():
    syncer = CRDTJournalSynchronizer()
    mac_log = [
        {"ts": 100.0, "category": "thought", "summary": "Mac boot", "payload": {"sci": 0.82}, "origin_node": "mac"},
        {"ts": 102.0, "category": "safety", "summary": "Watchdog nominal", "payload": {"sci": 0.85}, "origin_node": "mac"},
    ]
    android_log = [
        {"ts": 100.0, "category": "thought", "summary": "Mac boot", "payload": {"sci": 0.82}, "origin_node": "mac"},
        {"ts": 101.0, "category": "vision", "summary": "Phone camera active", "payload": {"sci": 0.88, "meta_intervention": "inject_novelty_interrupt"}, "origin_node": "android"},
    ]
    merged = syncer.merge_streams(mac_log, android_log)
    assert merged["total_count"] == 3
    assert [e["summary"] for e in merged["merged_entries"]] == [
        "Mac boot",
        "Phone camera active",
        "Watchdog nominal",
    ]

    dream = DreamConsolidationEngine().consolidate(merged["merged_entries"])
    assert dream["replayed_count"] == 3
    assert dream["causal_binding_score"] > 0.75
    assert len(dream["consolidated_lessons"]) == 3

def test_m41_hud_routes_and_daemon_script():
    assert Path("scripts/install_continuity_daemons.sh").exists()

    code, ctype, body = termux_hud.handle_m28_http_get("/api/v41/consolidate")
    assert code == 200
    assert "application/json" in ctype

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

    h = DummyHandler(
        "/api/v41/crdt-sync",
        {
            "local_entries": [{"ts": 1.0, "category": "a", "summary": "one"}],
            "remote_entries": [{"ts": 2.0, "category": "b", "summary": "two"}],
        },
    )
    h.do_POST()
    assert sent["code"] == 200
    assert sent["obj"]["total_count"] == 2
