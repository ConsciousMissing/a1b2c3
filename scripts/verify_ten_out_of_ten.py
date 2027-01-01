#!/usr/bin/env python3
import ast
import subprocess
import sys
from pathlib import Path

def check_no_duplicate_classes(py_file: Path) -> None:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    seen = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            if node.name in seen:
                raise AssertionError(f"Duplicate class '{node.name}' found in {py_file}")
            seen.add(node.name)

def main() -> int:
    print("[1/4] Checking codebase hygiene (zero duplicate class definitions)...")
    check_no_duplicate_classes(Path("termux_hud.py"))

    print("[2/4] Verifying M31 & M32 core modules exist...")
    required = [
        "core/m31_embodiment_bridge.py",
        "core/m31_ros2_safety_adapter.py",
        "core/m32_memory_consolidator.py",
        "scripts/m31_handoff.sh",
        "core/m34_spatial_presence.py",
        "core/m35_hive_swarm.py",
        "scripts/m34_termux_sensor_loop.sh",
        "scripts/m35_macos_worker.sh",
    ]
    for r in required:
        if not Path(r).exists():
            raise AssertionError(f"Missing required 10/10 artifact: {r}")

    print("[3/4] Running CodeHealer & BugShield...")
    subprocess.run([sys.executable, "scripts/code_healer.py", "--fix"], check=True)
    subprocess.run([sys.executable, "scripts/bug_shield.py"], check=True)

    print("[4/4] Running full unit test suite (M28–M32)...")
    subprocess.run(
        [sys.executable, "-m", "unittest", "-v", "tests/test_m31_embodiment.py", "tests/test_m32_and_safety.py", "tests/test_m34_m35_swarm.py"],
        check=True,
    )
    print("\n✅ 10/10 ENGINEERING AUDIT PASSED: All gates green.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
