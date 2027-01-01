import difflib
import json
import os
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional
from core.parasitic_slam import ParasiticSpatialMirror
from core.v10_swarm_curiosity import SwarmCuriosityEngine

class AutonomousEvolutionBridge:
    """Bridges Allostatic Core with Ollama health, Swarm Curiosity, and SelfPatchReview synthesis."""

    def __init__(self, system_ref: Any, core_ref: Any):
        self.sys = system_ref
        self.core = core_ref
        self.swarm = SwarmCuriosityEngine()
        self.slam = ParasiticSpatialMirror()
        self._last_ollama_check: float = 0.0
        self._ollama_status: Dict[str, Any] = {"reachable": False, "models": []}

    def probe_ollama_daemon(self, force: bool = False) -> Dict[str, Any]:
        now = time.time()
        if not force and (now - self._last_ollama_check) < 15.0:
            return self._ollama_status
        self._last_ollama_check = now

        host = os.getenv("OLLAMA_HOST", "127.0.0.1:11434").strip()
        url = (host if host.startswith("http") else f"http://{host}").rstrip("/") + "/api/tags"
        try:
            with urllib.request.urlopen(url, timeout=0.4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
                self._ollama_status = {"reachable": True, "models": models, "host": host}
        except Exception as exc:
            self._ollama_status = {"reachable": False, "models": [], "host": host, "error": str(exc)[:80]}
        return self._ollama_status

    def coordinate_swarm_step(self) -> Dict[str, Any]:
        state = self.core.sense_allostasis()
        mode = state.metabolic_mode.upper()
        beacon = self.swarm.build_beacon(self.slam, mode=mode)

        if state.metabolic_mode == "survival_conserve":
            return {
                "node_id": self.swarm.node_id,
                "swarm_role": "rest_and_offload",
                "mode": mode,
                "beacon_bytes": len(beacon),
                "peers_known": len(self.swarm.peers),
                "frontier": None,
            }

        frontier = self.swarm.plan_curiosity_frontier(self.slam)
        return {
            "node_id": self.swarm.node_id,
            "swarm_role": "active_explorer",
            "mode": mode,
            "beacon_bytes": len(beacon),
            "peers_known": len(self.swarm.peers),
            "frontier": frontier,
        }

    @staticmethod
    def build_unified_diff(rel_path: str, old_text: str, new_text: str) -> str:
        old_lines = old_text.splitlines(keepends=True)
        new_lines = new_text.splitlines(keepends=True)
        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{rel_path}",
            tofile=f"b/{rel_path}",
        )
        body = "".join(diff)
        return f"diff --git a/{rel_path} b/{rel_path}\n{body}" if body.strip() else ""

    def synthesize_and_stage_patch(
        self,
        rel_path: str,
        new_content: str,
        description: str,
        tests: Optional[List[str]] = None,
        auto_test: bool = True,
    ) -> Dict[str, Any]:
        guard = getattr(self.sys, "evolution_guard", None)
        if guard:
            profile = guard.select_execution_profile(task_complexity=0.9)
            if not profile["allow_self_evolution"]:
                return {
                    "ok": False,
                    "stage": "allostatic_gate",
                    "reason": f"Blocked by metabolic mode: {profile['metabolic_mode']}",
                }

        reviewer = getattr(self.sys, "self_patch_review", None)
        if reviewer is None:
            return {"ok": False, "stage": "init", "reason": "SelfPatchReview unavailable"}

        target_file = Path(reviewer.root) / rel_path
        if not target_file.exists():
            return {"ok": False, "stage": "target_check", "reason": f"File not found: {rel_path}"}

        # Syntax check candidate before generating unified diff
        try:
            compile(new_content, rel_path, "exec")
        except SyntaxError as exc:
            self.core.calibrator.record_outcome("teleology", False)
            return {"ok": False, "stage": "syntax_gate", "reason": f"SyntaxError: {exc}"}

        old_content = target_file.read_text(encoding="utf-8")
        patch_diff = self.build_unified_diff(rel_path, old_content, new_content)
        if not patch_diff.strip():
            return {"ok": False, "stage": "diff_gate", "reason": "No changes detected"}

        test_list = tests or ["tests/test_ht_core.py"]
        proposal = reviewer.propose(description=description, patch=patch_diff, tests=test_list)
        pid = proposal["id"]

        if auto_test and hasattr(reviewer, "test"):
            tested = reviewer.test(pid)
            passed = bool((tested.get("test_result") or {}).get("passed"))
            self.core.calibrator.record_outcome("teleology", passed)
            return {"ok": passed, "stage": "sandbox_tested", "proposal": tested}

        return {"ok": True, "stage": "proposed", "proposal": proposal}
