"""Milestone 40: Merkle-Chained SQLite WAL Continuity & Self-Journal."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


class ContinuitySelfJournal:
    """Append-only, SHA-256 hash-chained SQLite WAL journal for uninterrupted cross-restart continuity."""

    GENESIS_HASH = "0" * 64

    def __init__(self, db_path: str = "data/auren_continuity_journal.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS journal_entries (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts REAL NOT NULL,
                    category TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    prev_hash TEXT NOT NULL,
                    entry_hash TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS runtime_checkpoints (
                    subsystem TEXT PRIMARY KEY,
                    updated_ts REAL NOT NULL,
                    state_json TEXT NOT NULL
                )
                """
            )

    def _latest_hash(self, conn: sqlite3.Connection) -> str:
        row = conn.execute(
            "SELECT entry_hash FROM journal_entries ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        return str(row[0]) if row else self.GENESIS_HASH

    def log_event(
        self,
        category: str,
        summary: str,
        payload: Optional[Dict[str, Any]] = None,
        ts: Optional[float] = None,
    ) -> Dict[str, Any]:
        now = float(ts if ts is not None else time.time())
        cat = str(category or "thought").strip()
        text = str(summary or "").strip()
        payload_str = json.dumps(payload or {}, sort_keys=True, separators=(",", ":"))

        with self._connect() as conn:
            prev_hash = self._latest_hash(conn)
            canonical = f"{now:.6f}|{cat}|{text}|{payload_str}|{prev_hash}".encode("utf-8")
            entry_hash = hashlib.sha256(canonical).hexdigest()
            cur = conn.execute(
                """
                INSERT INTO journal_entries (ts, category, summary, payload_json, prev_hash, entry_hash)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (now, cat, text, payload_str, prev_hash, entry_hash),
            )
            seq = int(cur.lastrowid)

        return {
            "seq": seq,
            "ts": now,
            "category": cat,
            "summary": text,
            "prev_hash": prev_hash,
            "entry_hash": entry_hash,
        }

    def save_checkpoint(self, subsystem: str, state: Dict[str, Any]) -> None:
        now = time.time()
        state_str = json.dumps(state, sort_keys=True, separators=(",", ":"))
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO runtime_checkpoints (subsystem, updated_ts, state_json)
                VALUES (?, ?, ?)
                ON CONFLICT(subsystem) DO UPDATE SET
                    updated_ts = excluded.updated_ts,
                    state_json = excluded.state_json
                """,
                (str(subsystem), now, state_str),
            )

    def load_checkpoint(self, subsystem: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT state_json FROM runtime_checkpoints WHERE subsystem = ?",
                (str(subsystem),),
            ).fetchone()
        return json.loads(row[0]) if row else None

    def recent_entries(self, limit: int = 20, category: Optional[str] = None) -> List[Dict[str, Any]]:
        lim = max(1, min(500, int(limit)))
        with self._connect() as conn:
            if category:
                rows = conn.execute(
                    """
                    SELECT seq, ts, category, summary, payload_json, prev_hash, entry_hash
                    FROM journal_entries WHERE category = ? ORDER BY seq DESC LIMIT ?
                    """,
                    (str(category), lim),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT seq, ts, category, summary, payload_json, prev_hash, entry_hash
                    FROM journal_entries ORDER BY seq DESC LIMIT ?
                    """,
                    (lim,),
                ).fetchall()
        return [
            {
                "seq": r[0],
                "ts": r[1],
                "category": r[2],
                "summary": r[3],
                "payload": json.loads(r[4]),
                "prev_hash": r[5],
                "entry_hash": r[6],
            }
            for r in rows
        ]

    def verify_chain(self) -> Dict[str, Any]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT seq, ts, category, summary, payload_json, prev_hash, entry_hash FROM journal_entries ORDER BY seq ASC"
            ).fetchall()

        expected_prev = self.GENESIS_HASH
        for seq, ts, cat, text, payload_str, prev_hash, entry_hash in rows:
            if prev_hash != expected_prev:
                return {"valid": False, "broken_seq": seq, "reason": "prev_hash_mismatch", "count": len(rows)}
            canonical = f"{ts:.6f}|{cat}|{text}|{payload_str}|{prev_hash}".encode("utf-8")
            recomputed = hashlib.sha256(canonical).hexdigest()
            if recomputed != entry_hash:
                return {"valid": False, "broken_seq": seq, "reason": "entry_hash_tampered", "count": len(rows)}
            expected_prev = entry_hash

        return {"valid": True, "count": len(rows), "head_hash": expected_prev}
