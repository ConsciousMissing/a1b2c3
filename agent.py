#!/data/data/com.termux/files/usr/bin/env python3
import argparse
import os
import subprocess
import time
from collections import defaultdict
from pathlib import Path
from engine.scanner import scan_workspace
from engine.patcher import call_universal_llm, isolate_and_commit_git, resolve_llm_provider
from engine.notifier import dispatch_google_alerts

def get_dir_snapshot(target: Path) -> dict[str, float]:
    if target.is_file():
        return {str(target): target.stat().st_mtime}
    snap = {}
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in {".git", "node_modules", "__pycache__", "venv"}]
        for f in files:
            if not f.endswith(".bak"):
                p = Path(root) / f
                try:
                    snap[str(p)] = p.stat().st_mtime
                except OSError:
                    pass
    return snap

def ensure_git_baseline(repo_dir: Path):
    if not (repo_dir / ".git").exists():
        subprocess.run(["git", "init", "-q"], cwd=repo_dir)
        subprocess.run(["git", "config", "user.email", "auren@kryptickode.local"], cwd=repo_dir)
        subprocess.run(["git", "config", "user.name", "Auren AI Agent"], cwd=repo_dir)
        subprocess.run(["git", "add", "."], cwd=repo_dir)
        subprocess.run(["git", "commit", "-q", "-m", "chore: baseline snapshot before Auren patch"], cwd=repo_dir)

def process_workspace(target: Path, auto_fix: bool, git_isolate: bool):
    findings = scan_workspace(str(target))
    if not findings:
        print("[AUREN] Workspace clean. 0 vulnerabilities detected.")
        return

    grouped = defaultdict(list)
    for item in findings:
        grouped[item["path"]].append(item)

    print(f"\n[AUREN ALERT] Detected {len(findings)} issue(s) in {len(grouped)} file(s):")
    for fpath, issues in grouped.items():
        print(f"  * {fpath}")
        for iss in issues:
            print(f"      -> [Line {iss['line']}] [{iss['severity']}] {iss['message']}")

    if not auto_fix:
        dispatch_google_alerts(target.name, findings, [])
        return

    repo_root = (target if target.is_dir() else target.parent).resolve()
    if git_isolate:
        ensure_git_baseline(repo_root)

    patched_files = []
    for fpath, issues in grouped.items():
        p = Path(fpath)
        original = p.read_text(encoding="utf-8", errors="ignore")
        try:
            fixed = call_universal_llm(fpath, original, issues)
            if fixed != original:
                p.write_text(fixed, encoding="utf-8")
                patched_files.append(str(p.resolve()))
                print(f"[AUREN HEALED] Patched -> {fpath}")
        except Exception as e:
            print(f"[AUREN ERROR] Failed patching {fpath}: {e}")

    report = ""
    if patched_files and git_isolate:
        report = isolate_and_commit_git(repo_root, patched_files)
        print("\n[AUREN GIT AUDIT]\n" + report)
    dispatch_google_alerts(target.name, findings, patched_files, report)

    try:
        from core.sovereign_consciousness import SovereignConsciousness
        _mind = SovereignConsciousness(db_path=str(repo_root / "auren_mind.db"))
        verdict = _mind.evaluate_conscience(f"sweep {target.name} fix={auto_fix}")
        if not verdict.allowed:
            print(f"[AUREN CONSCIENCE BLOCK] {verdict.reasoning}")
            return 1
        if findings:
            _mind.perceive_event("system_error", f"{len(findings)} security issue(s) in {target.name}")
        else:
            _mind.perceive_event("task_solved", f"Clean security sweep on {target.name}")
        dream = _mind.consolidate_dreams()
        print(f"[AUREN CONSCIOUSNESS] {dream}")
    except Exception as _ce:
        print(f"[AUREN CONSCIOUSNESS NOTE] {_ce}")


def main():
    parser = argparse.ArgumentParser(description="AUREN AI: Real-Time Google AI Security & Coding Agent")
    parser.add_argument("target", help="File or repository directory to watch/heal")
    parser.add_argument("--fix", action="store_true", help="Enable autonomous error erasing")
    parser.add_argument("--watch", action="store_true", help="Run in real-time continuous daemon mode")
    parser.add_argument("--no-git", action="store_true", help="Disable automatic Git branch isolation")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    prov = resolve_llm_provider(); mode = f"{prov[2]} ({prov[0].split("/")[2]})" if prov else "OFFLINE DETERMINISTIC"
    print(f"=== AUREN AI AGENT INITIALIZED [Engine: {mode}] ===")

    if not args.watch:
        process_workspace(target, auto_fix=args.fix, git_isolate=not args.no_git)
        return

    print(f"[AUREN LIVE] Watching '{target}' in real time (Ctrl+C to stop)...")
    last_snap = {}
    while True:
        current_snap = get_dir_snapshot(target)
        if current_snap != last_snap:
            process_workspace(target, auto_fix=args.fix, git_isolate=not args.no_git)
            last_snap = get_dir_snapshot(target)
        time.sleep(1.0)

if __name__ == "__main__":
    main()
