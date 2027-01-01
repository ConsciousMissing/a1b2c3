import pytest
from core.darwinian_mutator import SandboxedExecutor
from core.goal_synthesizer import AurenMemoryStore
from core.homeostasis_loop import AurenHomeostasis
from core.proposal_bridge import ProposalGateViolation, emit_verified_proposal


def test_counter_goal_deduplication_and_promotion(tmp_path):
    store = AurenMemoryStore(str(tmp_path / "test.db"), promotion_threshold=3)
    goal = {
        "task_id": "g_001",
        "title": "Optimize RAG latency",
        "bottleneck_type": "LATENCY",
        "proposed_solution": "Add LRU cache",
        "acceptance_criteria": "<50ms",
        "estimated_roi_score": 4.2,
    }
    assert "PROPOSED" in store.upsert_counter_goal(goal)
    assert "PROPOSED" in store.upsert_counter_goal(goal)
    assert "QUEUED" in store.upsert_counter_goal(goal)


def test_ast_audit_blocks_dangerous_imports():
    executor = SandboxedExecutor()
    res = executor.run_tool_test("import os\nos.system('echo hacked')", "assert True")
    assert res["passed"] is False
    assert res["stage"] == "AST_AUDIT"


def test_sandbox_passes_safe_optimization():
    executor = SandboxedExecutor()
    code = "from functools import lru_cache\n@lru_cache(maxsize=8)\ndef f(x): return x * 2"
    res = executor.run_tool_test(code, "assert f(4) == 8")
    assert res["passed"] is True


def test_homeostasis_downshifts_to_safe_mode():
    homeo = AurenHomeostasis(max_consecutive_failures=3)
    assert homeo.recover("VisionMesh", "timeout")["status"] == "RECOVERING"
    assert homeo.recover("VisionMesh", "timeout")["status"] == "RECOVERING"
    res = homeo.recover("VisionMesh", "timeout")
    assert res["status"] == "SAFE_MODE"
    assert "Quarantine VisionMesh" in res["rule"]


def test_proposal_gate_blocks_protected_files():
    with pytest.raises(ProposalGateViolation):
        emit_verified_proposal("g_bad", "core/hardware_watchdog.py", "x = 1", 1.0)
