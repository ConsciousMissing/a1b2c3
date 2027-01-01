import json, os, subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict

class SleepConsolidationBridge:
    def __init__(self, export_dir: str = "./consolidation_out"):
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def can_consolidate(self) -> bool:
        try:
            out = subprocess.check_output(["termux-battery-status"], timeout=3)
            bat = json.loads(out.decode("utf-8"))
            return bat.get("status") in ("CHARGING", "FULL") and bat.get("temperature", 30.0) < 38.0 and os.getloadavg()[0] < 2.5
        except Exception:
            return False

    def export_lora_episodes(self, episodes: List[Dict[str, str]]) -> str:
        if not self.can_consolidate():
            return "DEFERRED: Not on cool AC power."
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        out_file = self.export_dir / f"auren_sleep_lora_{stamp}.jsonl"
        with out_file.open("w", encoding="utf-8") as f:
            for ep in episodes:
                f.write(json.dumps({"instruction": ep.get("prompt", ""), "output": ep.get("response", ""), "timestamp": stamp}) + "\n")
        return f"CONSOLIDATED: {len(episodes)} episodes -> {out_file}"
