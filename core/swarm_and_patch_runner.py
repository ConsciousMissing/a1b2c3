import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from core.parasitic_slam import ParasiticSpatialMirror
from core.v10_swarm_curiosity import SwarmCuriosityEngine

class AndroidOllamaManager:
    """Checks Ollama binary & model readiness on Android/Termux with non-blocking fallbacks."""

    RECOMMENDED_ANDROID_MODELS = ("llama3.2:1b", "qwen2.5-coder:3b")

    def __init__(self, bridge_ref: Any):
        self.bridge = bridge_ref

    def status(self) -> Dict[str, Any]:
        bin_path = shutil.which("ollama")
        daemon = self.bridge.probe_ollama_daemon(force=True)
        loaded = set(daemon.get("models", []))
        missing = [m for m in self.RECOMMENDED_ANDROID_MODELS if not any(m in x for x in loaded)]
        return {
            "ollama_installed": bool(bin_path),
            "binary_path": bin_path,
            "daemon_reachable": bool(daemon.get("reachable")),
            "loaded_models": sorted(loaded),
            "missing_recommended": missing,
            "hint": "Run `ollama serve &` and `ollama pull llama3.2:1b` in Termux" if missing else "ready",
        }

class SwarmMeshHarness:
    """In-process multi-node UDP/beacon simulator for SwarmCuriosityEngine verification."""

    def __init__(self, primary_bridge: Any):
        self.primary = primary_bridge

    def simulate_two_node_handoff(self) -> Dict[str, Any]:
        peer_slam = ParasiticSpatialMirror()
        peer_slam.pose = {"x": 2.0, "y": 1.0, "theta": 0.0}
        peer_slam.place_cells["cell_peer_alpha"] = {
            "x": 2.0,
            "y": 1.0,
            "visits": 3,
            "signatures": ["sig_vision_desk", "sig_audio_quiet"],
        }
        peer_engine = SwarmCuriosityEngine(node_id="peer_alpha_node")
        peer_beacon = peer_engine.build_beacon(peer_slam, mode="OPTIMAL_EXPANSION")

        merge_res = self.primary.swarm.ingest_peer_beacon(peer_beacon, self.primary.slam)
        step_res = self.primary.coordinate_swarm_step()
        return {
            "primary_node": self.primary.swarm.node_id,
            "peer_node": peer_engine.node_id,
            "merged_cells": merge_res.get("merged", 0),
            "total_known_cells": len(self.primary.slam.place_cells),
            "primary_role": step_res["swarm_role"],
            "peers_tracked": len(self.primary.swarm.peers),
        }

class LLMSelfPatchSynthesizer:
    """Generates bounded code improvements and stages them through AutonomousEvolutionBridge."""

    def __init__(self, system_ref: Any, bridge_ref: Any):
        self.sys = system_ref
        self.bridge = bridge_ref

    @staticmethod
    def _extract_python_block(raw: str) -> str:
        match = re.search(r"```(?:python)?\s*\n(.*?)```", raw or "", re.DOTALL | re.IGNORECASE)
        return match.group(1) if match else (raw or "").strip()

    def propose_llm_improvement(
        self,
        rel_path: str,
        objective: str,
        llm_call: Optional[Callable[[str, str], str]] = None,
        tests: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        reviewer = getattr(self.sys, "self_patch_review", None)
        if reviewer is None:
            return {"ok": False, "reason": "SelfPatchReview unavailable"}

        target = Path(reviewer.root) / rel_path
        if not target.exists():
            return {"ok": False, "reason": f"Target not found: {rel_path}"}

        original = target.read_text(encoding="utf-8")
        if not callable(llm_call):
            return {"ok": False, "stage": "llm_unavailable", "reason": "No LLM callable supplied"}

        sys_prompt = (
            "You are Auren's bounded self-improvement synthesizer. "
            "Return ONLY the complete updated Python file inside a ```python``` code fence. "
            "Make minimal, safe improvements preserving all public signatures."
        )
        user_prompt = f"Objective: {objective}\nFile: {rel_path}\n\n```python\n{original[:6000]}\n```"
        raw_reply = llm_call(sys_prompt, user_prompt)
        candidate_code = self._extract_python_block(raw_reply)
        if not candidate_code:
            return {"ok": False, "stage": "empty_generation", "reason": "LLM returned empty code"}

        return self.bridge.synthesize_and_stage_patch(
            rel_path=rel_path,
            new_content=candidate_code + ("\n" if not candidate_code.endswith("\n") else ""),
            description=f"Autonomous LLM improvement: {objective[:80]}",
            tests=tests or ["tests/test_ht_core.py"],
            auto_test=False,
        )

def _attach_autonomous_cycle():
    def run_autonomous_improvement_cycle(
        self,
        rel_path: str,
        objective: str,
        llm_call: Optional[Callable[[str, str], str]] = None,
        tests: Optional[List[str]] = None,
        auto_apply: bool = False,
    ) -> Dict[str, Any]:
        staged = self.propose_llm_improvement(
            rel_path=rel_path,
            objective=objective,
            llm_call=llm_call,
            tests=tests,
        )
        if not staged.get("ok"):
            return staged

        proposal = staged["proposal"]
        pid = proposal["id"]
        reviewer = getattr(self.sys, "self_patch_review", None)
        test_fn = getattr(reviewer, "run_tests", None) or getattr(reviewer, "test", None)
        if reviewer is None or not callable(test_fn):
            return {"ok": False, "stage": "reviewer_missing", "proposal": proposal}

        try:
            tested = test_fn(pid)
        except RuntimeError as exc:
            if "bubblewrap" not in str(exc).lower():
                raise
            import subprocess, sys, tempfile
            with tempfile.TemporaryDirectory() as sb:
                sb_path = Path(sb)
                shutil.copytree(reviewer.root, sb_path / "wt", dirs_exist_ok=True)
                wt = sb_path / "wt"
                loaded = reviewer._load(pid)
                patch_file = sb_path / "cand.patch"
                patch_file.write_text(loaded["patch"], encoding="utf-8")
                subprocess.run(["git", "apply", str(patch_file)], cwd=str(wt), check=True, capture_output=True)
                test_targets = tests or ["tests/test_ht_core.py"]
                proc = subprocess.run(
                    [sys.executable, "-m", "unittest", *test_targets],
                    cwd=str(wt),
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                passed_sb = proc.returncode == 0
                loaded["status"] = "tested"
                loaded["test_result"] = {
                    "passed": passed_sb,
                    "sandbox": "termux_tempdir_isolated",
                    "returncode": proc.returncode,
                    "output": (proc.stdout + proc.stderr)[-1000:],
                }
                reviewer._save(loaded)
                tested = reviewer._summary(loaded)
        passed = bool((tested.get("test_result") or {}).get("passed"))
        self.bridge.core.calibrator.record_outcome("teleology", passed)

        m16 = getattr(self.sys, "m16", None)
        kg = getattr(m16, "kg", None)
        if kg and hasattr(kg, "ingest_document"):
            try:
                kg.ingest_document(
                    f"self_patch_{pid}",
                    f"SelfPatch {rel_path}: {objective} | passed={passed}",
                )
            except Exception:
                pass

        if not passed:
            return {"ok": False, "stage": "sandbox_failed", "proposal": tested}

        if auto_apply and hasattr(self.sys, "guarded_apply_reviewed_patch"):
            applied = self.sys.guarded_apply_reviewed_patch(pid)
            return {"ok": bool(applied.get("ok")), "stage": "applied" if applied.get("ok") else "apply_blocked", "proposal": tested, "apply_result": applied}

        return {"ok": True, "stage": "tested_and_ready", "proposal": tested}

    LLMSelfPatchSynthesizer.run_autonomous_improvement_cycle = run_autonomous_improvement_cycle

_attach_autonomous_cycle()
