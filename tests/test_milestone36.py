import pytest

from core.m36_av_stream_router import LowLatencyAVStreamRouter
from core.m36_hil_replay import HILTraceReplayEngine
from core.m36_hive_delta_sync import HiveDeltaSyncProtocol
from core.m36_pr_pipeline import AutonomousPRPipeline


def test_m36_hil_replay_verifies_packets_and_estop():
    hil = HILTraceReplayEngine(":memory:")
    try:
        hil.record_frame(1000.0, 92.0, 28.0, False, False, [0.4, -0.4, 0.0, 0.0])
        hil.record_frame(1001.0, 91.0, 28.5, False, True, [0.9, 0.9, 0.9, 0.9])
        report = hil.replay_all()
        assert report["frames_replayed"] == 2
        assert report["estop_zero_violations"] == 0
        assert report["all_packets_verified"] is True
        assert report["frames"][0]["state"] == "nominal_explore"
    finally:
        hil.close()


def test_m36_hive_delta_sync_hmac_and_compression():
    node_a = HiveDeltaSyncProtocol("pocket-android", "s3cr3t-m36-key")
    node_b = HiveDeltaSyncProtocol("mac-workstation", "s3cr3t-m36-key")
    rogue = HiveDeltaSyncProtocol("rogue-node", "wrong-key")

    beacon = node_a.build_peer_beacon(role="pocket_android", port=8767, ts=2000.0)
    assert node_b.verify_peer_beacon(beacon, now=2002.0) is True
    assert "pocket-android" in node_b.verified_peers
    assert rogue.verify_peer_beacon(beacon, now=2002.0) is False

    records = [{"id": f"mem-{i}", "text": "Allostatic thermal threshold verified"} for i in range(12)]
    bundle = node_a.pack_memory_delta(records)
    unpacked = node_b.unpack_memory_delta(bundle)
    assert len(unpacked) == 12
    assert unpacked[0]["id"] == "mem-0"

    with pytest.raises(ValueError):
        rogue.unpack_memory_delta(bundle)


def test_m36_pr_pipeline_requires_sandbox_verification(tmp_path):
    pipe = AutonomousPRPipeline(repo_root=tmp_path)
    with pytest.raises(RuntimeError):
        pipe.submit_verified_proposal({"id": "p-1", "sandbox_passed": False}, "auren/fix-1", "Fix")

    res = pipe.submit_verified_proposal(
        {"id": "p-2", "sandbox_passed": True, "summary": "Optimize memory ranker"},
        "auren/fix-2", "Optimize memory ranker", dry_run=True,
    )
    assert res["ok"] is True
    assert "--draft" in res["command"]


def test_m36_av_stream_router_barge_in_flushes_queues():
    router = LowLatencyAVStreamRouter(max_audio_chunks=2, max_video_frames=2)
    router.push_audio_chunk(b"\x01\x02", seq=1)
    router.push_audio_chunk(b"\x03\x04", seq=2)
    router.push_audio_chunk(b"\x05\x06", seq=3)
    router.push_video_frame("ZmFrZWpwZWc=", seq=1)
    assert router.dropped_frames == 1

    assert router.trigger_barge_in() == 3
    assert router.barge_in_count == 1
    assert router.drain_batch() == {"audio": [], "video": []}

def test_m36_termux_hud_routes():
    import json
    from termux_hud import render_get_response
    status, ctype, body = render_get_response("/api/v36/status")
    assert status == 200
    data = json.loads(body.decode("utf-8"))
    assert data["milestone"] == 36
    assert "barge_in_count" in data
