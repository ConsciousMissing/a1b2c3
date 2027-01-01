import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List


class AutonomousPRPipeline:
    """Stages sandbox-verified candidate patches onto a feature branch and opens a draft GitHub PR."""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = Path(repo_root).resolve()

    def build_pr_command(self, branch_name: str, title: str, body_summary: str, base_branch: str = "main") -> List[str]:
        if not re.match(r"^[a-zA-Z0-9._/-]+$", branch_name) or branch_name == base_branch:
            raise ValueError(f"Unsafe or invalid target branch name: {branch_name}")
        return [
            "gh", "pr", "create", "--draft",
            "--base", base_branch, "--head", branch_name,
            "--title", title, "--body", body_summary,
        ]

    def submit_verified_proposal(
        self, proposal: Dict[str, Any], branch_name: str, title: str, dry_run: bool = True,
    ) -> Dict[str, Any]:
        if not proposal.get("sandbox_passed", False):
            raise RuntimeError("Refusing to open PR: candidate proposal has not passed sandbox verification.")
        body = (
            f"## Autonomous Sandbox-Verified Proposal\n"
            f"- **Proposal ID:** `{proposal.get('id', 'unknown')}`\n"
            f"- **Sandbox Passed:** `{proposal.get('sandbox_passed')}`\n"
            f"- **Summary:** {proposal.get('summary', 'Automated self-patch candidate')}\n"
        )
        cmd = self.build_pr_command(branch_name=branch_name, title=title, body_summary=body)
        if dry_run:
            return {"ok": True, "dry_run": True, "command": cmd}
        proc = subprocess.run(cmd, cwd=self.repo_root, capture_output=True, text=True, check=False)
        return {
            "ok": proc.returncode == 0,
            "dry_run": False,
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }
