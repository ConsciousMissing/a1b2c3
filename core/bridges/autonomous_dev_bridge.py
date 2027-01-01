import hashlib, os, shutil, subprocess, tempfile
from pathlib import Path
from typing import Tuple

class AutonomousDevSandbox:
    def __init__(self, repo_root: str = "."):
        self.repo_root = Path(repo_root).resolve()

    def compute_merkle_root(self, target_dir: Path) -> str:
        hashes = []
        for root, dirs, files in os.walk(target_dir):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", ".venv")]
            for fname in sorted(files):
                fpath = Path(root) / fname
                h = hashlib.sha256(fpath.read_bytes()).hexdigest()
                hashes.append(f"{fpath.relative_to(target_dir)}:{h}")
        return hashlib.sha256("\n".join(hashes).encode("utf-8")).hexdigest()

    def verify_patch_in_sandbox(self, diff_file: str, test_cmd: str = "python3 -m unittest") -> Tuple[bool, str]:
        base_root = self.compute_merkle_root(self.repo_root)
        with tempfile.TemporaryDirectory(prefix="auren_sbx_") as tmp:
            sbx_path = Path(tmp) / "workspace"
            shutil.copytree(self.repo_root, sbx_path, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
            apply_res = subprocess.run(["git", "apply", str(Path(diff_file).resolve())], cwd=sbx_path, capture_output=True, text=True)
            if apply_res.returncode != 0:
                return False, f"Patch failed: {apply_res.stderr}"
            test_res = subprocess.run(test_cmd.split(), cwd=sbx_path, capture_output=True, text=True)
            new_root = self.compute_merkle_root(sbx_path)
            if test_res.returncode == 0:
                return True, f"PASS | {base_root[:12]} -> {new_root[:12]}"
            return False, f"FAIL:\n{test_res.stderr}"

    def run_tool_test(self, code: str, test_code: str):
        import ast
        tree = ast.parse(code)
        banned = {"os", "subprocess", "sys", "shutil", "socket"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import) and any(a.name.split(".")[0] in banned for a in node.names):
                return {"passed": False, "stage": "AST_AUDIT"}
            if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in banned:
                return {"passed": False, "stage": "AST_AUDIT"}
        ns = {}
        try:
            exec(compile(tree, "<sandbox>", "exec"), ns)
            exec(test_code, ns)
            return {"passed": True, "stage": "EXEC"}
        except Exception as e:
            return {"passed": False, "stage": "EXEC", "error": str(e)}
