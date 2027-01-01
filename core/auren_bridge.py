"""Bridge connecting a1b2c3's Zero-Bug Shield & Code Healer with Auren's Polyglot OAuth Engine."""
from pathlib import Path
from engine.scanner import scan_workspace
from engine.patcher import call_universal_llm
from engine.notifier import dispatch_google_alerts

def run_auren_security_sweep(target_path: str = ".", auto_heal: bool = False) -> dict:
    findings = scan_workspace(target_path)
    healed = []
    if auto_heal and findings:
        by_file = {}
        for f in findings:
            by_file.setdefault(f["path"], []).append(f)
        for fpath, issues in by_file.items():
            p = Path(fpath)
            orig = p.read_text(encoding="utf-8", errors="ignore")
            fixed = call_universal_llm(fpath, orig, issues)
            if fixed != orig:
                p.write_text(fixed, encoding="utf-8")
                healed.append(fpath)
    if findings:
        dispatch_google_alerts(Path(target_path).resolve().name, findings, healed)
    return {"total_findings": len(findings), "healed_files": healed, "findings": findings}
