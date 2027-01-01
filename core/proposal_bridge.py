class ProposalGateViolation(Exception):
    pass

PROTECTED_FILES = {"core/hardware_watchdog.py", "core/bug_shield.py", "core/metabolic_evolution_guard.py"}

def emit_verified_proposal(task_id: str, target_file: str, patch_code: str, roi_score: float) -> dict:
    if target_file in PROTECTED_FILES:
        raise ProposalGateViolation(f"Modification blocked for protected file: {target_file}")
    return {"task_id": task_id, "target_file": target_file, "roi": roi_score, "status": "VERIFIED"}
