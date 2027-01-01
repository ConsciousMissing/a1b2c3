import hashlib
import shutil
import time
from pathlib import Path
from typing import Any, Callable, Dict, Optional

class MetabolicEvolutionGuard:
    """Couples Allostatic metabolic modes to model routing and Merkle-verified self-modification."""

    def __init__(self, system_ref: Any, core_ref: Any, core_dir: str = "core"):
        self.sys = system_ref
        self.core = core_ref
        self.core_dir = Path(core_dir)
        self.last_merkle_root: str = self.compute_core_merkle_root()

    def compute_core_merkle_root(self) -> str:
        if not self.core_dir.exists():
            return "0" * 64
        hashes = []
        for path in sorted(self.core_dir.glob("*.py")):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            hashes.append(f"{path.name}:{digest}")
        root = hashlib.sha256("|".join(hashes).encode("utf-8")).hexdigest()
        self.last_merkle_root = root
        return root

    def select_execution_profile(self, task_complexity: float = 0.5) -> Dict[str, Any]:
        state = self.core.sense_allostasis()
        mode = state.metabolic_mode
        router = getattr(self.sys, "router", None)
        fast_model = getattr(router, "fast_model", "llama3.2:1b")
        logic_model = getattr(router, "logic_model", "qwen2.5-coder:3b")
        bridge = getattr(self.sys, "evolution_bridge", None)
        if bridge and hasattr(bridge, "probe_ollama_daemon"):
            od = bridge.probe_ollama_daemon()
            loaded = [m for m in od.get("models", []) if "embed" not in m]
            if od.get("reachable") and loaded:
                if not any(logic_model in m for m in loaded):
                    logic_model = loaded[0]
                if not any(fast_model in m for m in loaded):
                    fast_model = loaded[0]
        bridge = getattr(self.sys, "evolution_bridge", None)
        if bridge and hasattr(bridge, "probe_ollama_daemon"):
            od = bridge.probe_ollama_daemon()
            loaded = [m for m in od.get("models", []) if "embed" not in m]
            if od.get("reachable") and loaded:
                if not any(logic_model in m for m in loaded):
                    logic_model = loaded[0]
                if not any(fast_model in m for m in loaded):
                    fast_model = loaded[0]

        if mode == "survival_conserve":
            return {
                "metabolic_mode": mode,
                "selected_model": fast_model,
                "max_tokens": 256,
                "allow_deep_rag": False,
                "allow_self_evolution": False,
            }
        if mode == "throttle_depth":
            use_logic = task_complexity >= 0.8
            return {
                "metabolic_mode": mode,
                "selected_model": logic_model if use_logic else fast_model,
                "max_tokens": 512,
                "allow_deep_rag": True,
                "allow_self_evolution": False,
            }
        return {
            "metabolic_mode": mode,
            "selected_model": logic_model if task_complexity >= 0.45 else fast_model,
            "max_tokens": 1024,
            "allow_deep_rag": True,
            "allow_self_evolution": True,
        }

    def guarded_patch_apply(
        self,
        target_file: str,
        new_content: str,
        verify_fn: Optional[Callable[[], bool]] = None,
    ) -> Dict[str, Any]:
        profile = self.select_execution_profile(task_complexity=0.9)
        if not profile["allow_self_evolution"]:
            return {
                "applied": False,
                "reason": f"Blocked by allostatic mode: {profile['metabolic_mode']}",
                "merkle_root": self.compute_core_merkle_root(),
            }

        target = Path(target_file)
        if not target.exists():
            return {"applied": False, "reason": "Target file missing"}

        pre_root = self.compute_core_merkle_root()
        backup_bytes = target.read_bytes()

        try:
            target.write_text(new_content, encoding="utf-8")
            compile(new_content, str(target), "exec")

            shield = getattr(self.sys, "bug_shield", None)
            if shield and hasattr(shield, "run_full_audit"):
                audit = shield.run_full_audit(verify_cpp=False) or {}
                if int(audit.get("failed", 0)) > 0:
                    raise RuntimeError("BugShield audit failed after candidate patch")

            if callable(verify_fn) and not verify_fn():
                raise RuntimeError("Custom verification gate returned False")

            post_root = self.compute_core_merkle_root()
            self.core.calibrator.record_outcome("teleology", True, weight=1.5)
            return {
                "applied": True,
                "pre_merkle_root": pre_root,
                "post_merkle_root": post_root,
                "ts": time.time(),
            }
        except Exception as exc:
            target.write_bytes(backup_bytes)
            restored_root = self.compute_core_merkle_root()
            self.core.calibrator.record_outcome("teleology", False, weight=2.0)
            return {
                "applied": False,
                "rolled_back": True,
                "reason": str(exc),
                "merkle_root": restored_root,
            }
