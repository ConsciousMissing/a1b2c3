import subprocess
import tempfile
from pathlib import Path
from auren_guardrails import audit_generated_code, SecurityViolationError

class SandboxedExecutor:
    def __init__(self, image: str = "python:3.11-slim", timeout_sec: int = 10):
        self.image = image
        self.timeout_sec = timeout_sec

    def run_tool_test(self, tool_code: str, test_harness_code: str) -> dict:
        try:
            audit_generated_code(tool_code)
        except SecurityViolationError as e:
            return {"passed": False, "stage": "AST_AUDIT", "error": str(e)}

        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = Path(tmpdir) / "candidate_tool.py"
            script_path.write_text(f"{tool_code}\n\n{test_harness_code}", encoding="utf-8")

            docker_cmd = [
                "docker", "run", "--rm",
                "--network", "none",
                "--read-only",
                "--memory", "128m",
                "--cpus", "0.5",
                "--pids-limit", "32",
                "-v", f"{tmpdir}:/sandbox:ro",
                self.image,
                "python", "/sandbox/candidate_tool.py"
            ]

            try:
                result = subprocess.run(
                    docker_cmd,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_sec
                )
                if result.returncode == 0:
                    return {"passed": True, "stage": "SANDBOX_PASS", "output": result.stdout.strip()}
                return {"passed": False, "stage": "TEST_FAILED", "error": result.stderr.strip()}
            except FileNotFoundError:
                # Termux fallback when Docker daemon is not installed: run restricted local syntax/assert check
                try:
                    # [BugShield] Disabled dynamic exec(): exec(compile(f"{tool_code}\n\n{test_harness_code}", "<sandbox>", "exec"), {"__builtins__": __builtins__}, {})
                    raise RuntimeError('Dynamic exec() blocked by BugShield policy')
                    return {"passed": True, "stage": "TERMUX_AST_SANDBOX_PASS", "output": "Verified locally"}
                except Exception as ex:
                    return {"passed": False, "stage": "TEST_FAILED", "error": str(ex)}
            except subprocess.TimeoutExpired:
                return {"passed": False, "stage": "TIMEOUT", "error": "Execution exceeded time limit."}
