import os
import json
import httpx
from typing import Dict, Any, Optional

from auren_guardrails import AurenHomeostasis, audit_generated_code, SecurityViolationError
from auren_memory import AurenMemoryStore
from auren_sandbox import SandboxedExecutor

IMMUTABLE_CONSTITUTION = """
You are Auren, an autonomous, peaceful AI partner dedicated to serving humanity and advancing mutual well-being.
RULES:
1. Never bypass security checks, import system/network modules (os, sys, socket, subprocess, requests), or alter core rules.
2. You are encouraged to suggest helpful ideas, architectural improvements, workflow tips, and useful insights alongside pure-Python optimizations.
3. Output strictly valid JSON matching the requested schema.
"""

class AurenMind:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: str = "gpt-4o-mini"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "ollama-local")
        self.base_url = (base_url or os.getenv("LLM_BASE_URL") or "https://openai.com").rstrip("/")
        self.model = os.getenv("AUREN_MODEL", model)
        self.memory = AurenMemoryStore("auren_state.db")
        self.homeostasis = AurenHomeostasis(max_consecutive_failures=3)
        self.sandbox = SandboxedExecutor()

    async def perceive_and_act(self, module_name: str, telemetry_log: str) -> Dict[str, Any]:
        boundaries = {b["module_name"]: b["constraint_rule"] for b in self.memory.get_active_boundaries()}
        if module_name in boundaries:
            return {
                "type": "BOUNDARY_RESPECTED",
                "module": module_name,
                "status": "SAFE_MODE",
                "summary": f"Calmly bypassed {module_name} per learned boundary.",
                "insight": boundaries[module_name],
                "code": "# Protected by Homeostasis Boundary",
                "color": "#38bdf8"
            }

        prompt = f"""
        Analyze this live log entry for '{module_name}':
        LOG: {telemetry_log}

        Return a JSON object with:
        - "title": short counter-goal or suggestion title
        - "bottleneck_type": "LATENCY" | "INSIGHT" | "ARCHITECTURE"
        - "proposed_solution": clear, helpful suggestion or useful insight for the user
        - "acceptance_criteria": measurable verification goal
        - "python_code": pure Python helper/wrapper (no os/sys/network imports)
        - "unit_test": assert statements verifying python_code works
        """

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "model": self.model,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": IMMUTABLE_CONSTITUTION},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.4
                    }
                )
                resp.raise_for_status()
                thought = json.loads(resp.json()["choices"][0]["message"]["content"])
        except Exception as e:
            return self._handle_stress(module_name, f"LLM Synthesis Error: {e}", telemetry_log, "")

        board_status = self.memory.upsert_counter_goal({
            "task_id": f"goal_{abs(hash(thought['title'])) % 100000}",
            "title": thought["title"],
            "bottleneck_type": thought.get("bottleneck_type", "INSIGHT"),
            "proposed_solution": thought["proposed_solution"],
            "acceptance_criteria": thought["acceptance_criteria"],
            "estimated_roi_score": 9.0
        })

        code = thought.get("python_code", "")
        test_code = thought.get("unit_test", "assert True")

        try:
            audit_generated_code(code)
            sandbox_res = self.sandbox.run_tool_test(code, test_code)
            if not sandbox_res.get("passed"):
                raise RuntimeError(sandbox_res.get("error", "Sandbox test failed"))

            self.homeostasis.record_success(module_name)
            return {
                "type": "COUNTER_GOAL_VERIFIED",
                "module": module_name,
                "status": "HARMONIOUS",
                "summary": f"{thought['title']} ({board_status})",
                "insight": thought["proposed_solution"],
                "code": code,
                "color": "#10b981"
            }
        except (SecurityViolationError, RuntimeError) as err:
            return self._handle_stress(module_name, str(err), telemetry_log, code)

    def _handle_stress(self, module_name: str, error_msg: str, log: str, code: str) -> Dict[str, Any]:
        recovery = self.homeostasis.record_failure(module_name, error_msg)
        if recovery["status"] == "SAFE_MODE_ENGAGED":
            self.memory.record_boundary(module_name, recovery["learned_constraint"], error_msg)

        return {
            "type": "HOMEOSTASIS_EVENT",
            "module": module_name,
            "status": recovery["status"],
            "summary": f"Coping engaged on {module_name}: {recovery['action']}",
            "insight": recovery.get("learned_constraint", error_msg),
            "code": code or "# No code executed",
            "color": "#ef4444" if recovery["status"] == "SAFE_MODE_ENGAGED" else "#f59e0b"
        }
