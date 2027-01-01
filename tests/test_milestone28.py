from core.unified_triad_cortex import UnifiedTriadCortex


def test_triad_harmonious_synthesis(tmp_path):
    cortex = UnifiedTriadCortex(str(tmp_path / "triad.db"))
    state = cortex.ingest_sensory_frame(visual_motion=0.4, audio_energy=0.3, text_urgency=0.2, system_stress=0.1)
    assert state["coherence"] > 0.5
    assert state["senses"]["behavioral_posture"] == "ATTENTIVE_HARMONY"
    assert state["soul"]["integrity_hash"] == "VERIFIED"


def test_triad_protective_safe_mode_under_stress(tmp_path):
    cortex = UnifiedTriadCortex(str(tmp_path / "triad.db"))
    state = cortex.ingest_sensory_frame(visual_motion=0.8, audio_energy=0.9, text_urgency=0.9, system_stress=0.85)
    assert state["senses"]["behavioral_posture"] == "PROTECTIVE_SAFE_MODE"
    assert state["heart"]["serenity"] < 0.5
