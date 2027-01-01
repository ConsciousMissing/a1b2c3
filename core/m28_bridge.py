import asyncio
import json
import os
import sqlite3
from typing import Any, Dict, List
from core.rag_dag_ollama import (
    OllamaProvider,
    RagCoreEngine,
    SephoriousDiscoveryEngine,
    execute_m28_discovery_dag,
)


def _lookup_self_symbols(query: str) -> List[Dict[str, Any]]:
    terms = [t.lower() for t in query.split() if len(t) > 2]
    matches: List[Dict[str, Any]] = []
    for root, _, files in os.walk("core"):
        for fname in files:
            if not fname.endswith(".py"):
                continue
            fpath = os.path.join(root, fname)
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read().lower()
                if any(t in text or t in fname.lower() for t in terms):
                    matches.append({"file": fpath, "symbol": fname[:-3]})
            except OSError:
                continue
    return matches[:8]


def _read_telemetry_snapshot() -> Dict[str, Any]:
    return {
        "drift_detected": False,
        "tilt_safe": True,
        "mode": "termux_m28_bridge",
    }


def run_discovery_query(query: str, use_cloud: bool = False) -> Dict[str, Any]:
    try:
        return asyncio.run(
            execute_m28_discovery_dag(
                query=query,
                self_code_lookup_fn=_lookup_self_symbols,
                telemetry_snapshot_fn=_read_telemetry_snapshot,
                use_cloud=use_cloud,
            )
        )
    except Exception as exc:
        symbols = _lookup_self_symbols(query)
        telem = _read_telemetry_snapshot()
        engine = SephoriousDiscoveryEngine(db_path="~/.auren/discoveries.db")
        events = engine.synthesize_live(
            query=query,
            rag_hits=[],
            code_symbols=symbols,
            telemetry=telem,
        )
        return {
            "answer": f"[Offline Synthesis] Matched {len(symbols)} symbol(s). (Ollama offline: {exc})",
            "discoveries": events,
            "rag_evidence": [],
            "code_symbols": symbols,
            "telemetry": telem,
        }


def ingest_path_to_rag(target_path: str) -> int:
    ollama = OllamaProvider()
    rag = RagCoreEngine(db_path="~/.auren/rag_index.db", ollama=ollama)
    total = 0
    if os.path.isfile(target_path):
        with open(target_path, "r", encoding="utf-8", errors="ignore") as f:
            total += rag.ingest(target_path, f.read())
    elif os.path.isdir(target_path):
        for root, _, files in os.walk(target_path):
            for fname in files:
                if fname.endswith((".py", ".md", ".txt", ".json")):
                    fpath = os.path.join(root, fname)
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        total += rag.ingest(fpath, f.read())
    return total


def list_recent_discoveries(limit: int = 15) -> List[Dict[str, Any]]:
    engine = SephoriousDiscoveryEngine(db_path="~/.auren/discoveries.db")
    with sqlite3.connect(engine.db_path) as conn:
        rows = conn.execute(
            "SELECT id, trace_id, category, summary, evidence_json, novelty_score, created_at "
            "FROM discovery_stream ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        {
            "id": r[0],
            "trace_id": r[1],
            "category": r[2],
            "summary": r[3],
            "evidence": json.loads(r[4]),
            "novelty_score": r[5],
            "created_at": r[6],
        }
        for r in rows
    ]
