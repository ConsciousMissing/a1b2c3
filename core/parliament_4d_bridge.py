import importlib
from typing import Any, Dict

def evaluate_parliament_4d(arousal: float, winner_source: str, voice_text: str = "") -> Dict[str, Any]:
    consensus_score = 0.5
    verdict = "HARMONIC_SYNTHESIS"
    topology = "TESSERACT_8_CELL"

    try:
        mod = importlib.import_module("core.intersubjective_parliament")
        for attr_name in ("IntersubjectiveParliament", "Parliament", "deliberate", "evaluate"):
            obj = getattr(mod, attr_name, None)
            if obj is None:
                continue
            inst = obj() if isinstance(obj, type) else obj
            if hasattr(inst, "deliberate"):
                res = inst.deliberate({"arousal": arousal, "source": winner_source, "text": voice_text})
                verdict = str(res)
                consensus_score = 0.85
                break
            elif callable(inst):
                res = inst({"arousal": arousal, "source": winner_source, "text": voice_text})
                verdict = str(res)
                consensus_score = 0.85
                break
    except Exception:
        # Deterministic fallback when parliament module has custom signature
        if arousal > 0.65:
            verdict = "HIGH_AROUSAL_GUARD"
            consensus_score = 0.90
        elif voice_text:
            verdict = "DIRECTIVE_ALIGNED"
            consensus_score = 0.80

    if consensus_score >= 0.85:
        topology = "24_CELL_COHERENCE"
    elif arousal > 0.45:
        topology = "16_CELL_EXPANSION"

    return {
        "parliament_verdict": verdict[:80],
        "consensus_score": round(consensus_score, 2),
        "topology_4d": topology,
    }
