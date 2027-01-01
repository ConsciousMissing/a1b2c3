"""Milestone 37: Episodic Memory Compactor."""
from __future__ import annotations
from typing import Dict, List


class EpisodicMemoryCompactor:
    """Deduplicates and summarizes episodic memory entries with salience retention."""

    def __init__(self, max_entries: int = 100) -> None:
        self.max_entries = max(1, int(max_entries))

    def compact(self, entries: List[Dict[str, object]], min_salience: float = 0.3) -> Dict[str, object]:
        seen = set()
        kept: List[Dict[str, object]] = []
        dropped = 0

        for item in entries:
            salience = float(item.get("salience", 0.5))
            summary = str(item.get("summary", item.get("text", ""))).strip()
            key = summary.lower()
            if not summary or salience < min_salience or key in seen:
                dropped += 1
                continue
            seen.add(key)
            kept.append({**item, "summary": summary, "salience": salience})

        kept.sort(key=lambda x: float(x.get("salience", 0.0)), reverse=True)
        if len(kept) > self.max_entries:
            dropped += len(kept) - self.max_entries
            kept = kept[: self.max_entries]

        return {
            "retained": kept,
            "retained_count": len(kept),
            "dropped_count": dropped,
        }
