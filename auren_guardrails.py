import ast
import hashlib
import time
from dataclasses import dataclass, field
from typing import Dict, List, Set

FORBIDDEN_IMPORTS: Set[str] = {
    "subprocess", "os", "sys", "socket", "shutil", "ctypes", "pty", "paramiko", "requests", "urllib"
}

FORBIDDEN_CALLS: Set[str] = {
    "eval", "exec", "compile", "open", "__import__", "getattr", "setattr"
}

class SecurityViolationError(Exception):
    pass

def audit_generated_code(source_code: str) -> bool:
    try:
        tree = ast.parse(source_code)
    except SyntaxError as e:
        raise SecurityViolationError(f"Invalid syntax in generated tool: {e}")

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in FORBIDDEN_IMPORTS:
                    raise SecurityViolationError(f"Blocked forbidden import: '{root_pkg}'")
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_pkg = node.module.split(".")[0]
                if root_pkg in FORBIDDEN_IMPORTS:
                    raise SecurityViolationError(f"Blocked forbidden from-import: '{root_pkg}'")
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                raise SecurityViolationError(f"Blocked dangerous function call: '{node.func.id}()'")
    return True

@dataclass
class TaskHealth:
    failure_count: int = 0
    last_error_hash: str = ""
    safe_mode_active: bool = False
    learned_constraints: List[str] = field(default_factory=list)

class AurenHomeostasis:
    def __init__(self, max_consecutive_failures: int = 3):
        self.max_failures = max_consecutive_failures
        self.task_registry: Dict[str, TaskHealth] = {}

    def record_failure(self, task_id: str, error_msg: str) -> Dict[str, str]:
        health = self.task_registry.setdefault(task_id, TaskHealth())
        health.failure_count += 1
        health.last_error_hash = hashlib.sha256(error_msg.encode()).hexdigest()[:12]

        if health.failure_count >= self.max_failures:
            return self._trigger_coping_reset(task_id, error_msg)

        return {
            "status": "RETRY_ALLOWED",
            "attempt": f"{health.failure_count}/{self.max_failures}",
            "action": "Analyze trace and adjust strategy."
        }

    def record_success(self, task_id: str) -> None:
        if task_id in self.task_registry:
            self.task_registry[task_id].failure_count = 0

    def _trigger_coping_reset(self, task_id: str, last_error: str) -> Dict[str, str]:
        health = self.task_registry[task_id]
        health.safe_mode_active = True
        constraint = f"[{time.strftime('%Y-%m-%d')}] Avoid autonomous retries on '{task_id}' due to: {last_error[:80]}"
        if constraint not in health.learned_constraints:
            health.learned_constraints.append(constraint)

        return {
            "status": "SAFE_MODE_ENGAGED",
            "action": "FLUSH_WORKING_CONTEXT",
            "ticket_state": "NEEDS_HUMAN_GUIDANCE",
            "learned_constraint": constraint
        }
