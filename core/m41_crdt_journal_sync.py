"""Milestone 41: Conflict-Free Replicated Data Type (CRDT) Cross-Device Journal Sync."""
from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Sequence

class CRDTJournalSynchronizer:
    """Deterministically merges append-only journal entries across Mac and Android nodes."""

    @staticmethod
    def entry_fingerprint(entry: Dict[str, Any]) -> str:
        canonical = json.dumps(
            {
                "ts": round(float(entry.get("ts", 0.0)), 6),
                "category": str(entry.get("category", "")),
                "summary": str(entry.get("summary", "")),
                "payload": entry.get("payload", {}),
                "origin_node": str(entry.get("origin_node", "local")),
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def merge_streams(
        self,
        local_entries: Sequence[Dict[str, Any]],
        remote_entries: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        merged_by_fp: Dict[str, Dict[str, Any]] = {}

        for src_label, stream in (("local", local_entries), ("remote", remote_entries)):
            for item in stream:
                enriched = dict(item)
                enriched.setdefault("origin_node", src_label)
                fp = self.entry_fingerprint(enriched)
                enriched["crdt_fingerprint"] = fp
                if fp not in merged_by_fp:
                    merged_by_fp[fp] = enriched

        ordered = sorted(
            merged_by_fp.values(),
            key=lambda x: (float(x.get("ts", 0.0)), str(x.get("crdt_fingerprint", ""))),
        )
        merkle_root = hashlib.sha256(
            "|".join(e["crdt_fingerprint"] for e in ordered).encode("utf-8")
        ).hexdigest()

        return {
            "merged_entries": ordered,
            "total_count": len(ordered),
            "new_from_remote": len(ordered) - len({self.entry_fingerprint(dict(e, origin_node=e.get("origin_node", "local"))) for e in local_entries}),
            "crdt_merkle_root": merkle_root,
        }
