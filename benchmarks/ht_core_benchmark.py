import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
import os
import tempfile
import time
from pathlib import Path
from auren_unified import UnifiedAurenSystem

os.environ["PYTEST_CURRENT_TEST"] = "1"

def run_benchmark() -> dict:
    with tempfile.TemporaryDirectory() as d:
        auren = UnifiedAurenSystem(
            voice_enabled=False,
            vision_enabled=False,
            db_path=os.path.join(d, "t.db"),
            mem_path=os.path.join(d, "m.db"),
            self_model_path=os.path.join(d, "s.db"),
        )
        ht, dispatcher = auren._ensure_ht_core()
        guard = auren.evolution_guard

        # 1. 100-turn mixed thermal & battery load profile
        static_tokens = 0
        adaptive_tokens = 0
        downshifts = 0
        for i in range(100):
            # Simulate realistic thermal ramp and recovery curve
            pressure = min(0.95, abs(((i % 40) - 20) / 20.0))
            auren.thermal_guard.thermal_pressure = pressure
            prof = guard.select_execution_profile(task_complexity=0.85)
            static_tokens += 1024
            adaptive_tokens += prof["max_tokens"]
            if prof["max_tokens"] < 1024:
                downshifts += 1

        token_savings_pct = round(((static_tokens - adaptive_tokens) / static_tokens) * 100.0, 2)

        # 2. Causal Do-Calculus Veto Accuracy under high stress
        auren.thermal_guard.thermal_pressure = 0.90
        veto_count = 0
        for _ in range(20):
            res = dispatcher.execute_cycle(
                llm_call=lambda s, u: '{"action": "consolidate", "reason": "bench_heavy_task"}'
            )
            if res.get("overridden_from") == "consolidate" and res["action"] == "stabilize":
                veto_count += 1

        # 3. Merkle Rollback Speed & Integrity across core/
        auren.thermal_guard.thermal_pressure = 0.05
        guard.core_dir = Path(d)
        cand = Path(d) / "bench_mod.py"
        cand.write_text("OK = True\n", encoding="utf-8")

        t0 = time.perf_counter()
        rb = guard.guarded_patch_apply(str(cand), "def invalid(:\n")
        rollback_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        auren.shutdown()
        return {
            "turns_simulated": 100,
            "static_token_budget": static_tokens,
            "adaptive_token_budget": adaptive_tokens,
            "token_budget_saved_pct": token_savings_pct,
            "metabolic_downshifts": downshifts,
            "causal_veto_accuracy_pct": round((veto_count / 20.0) * 100.0, 1),
            "merkle_rollback_ms": rollback_ms,
            "merkle_rollback_verified": bool(rb.get("rolled_back")),
        }

if __name__ == "__main__":
    report = run_benchmark()
    Path("benchmarks/ht_core_results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
