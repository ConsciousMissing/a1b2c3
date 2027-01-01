import asyncio
import hashlib
import json
import math
import os
import sqlite3
import time
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


class OllamaProvider:
    def __init__(
        self,
        local_host: str = "http://127.0.0.1:11434",
        cloud_host: str = "https://ollama.com",
        allow_cloud: bool = False,
    ):
        self.local_host = local_host.rstrip("/")
        self.cloud_host = cloud_host.rstrip("/")
        self.allow_cloud = allow_cloud or os.getenv("AUREN_ALLOW_OLLAMA_CLOUD") == "1"
        self.api_key = os.getenv("OLLAMA_API_KEY", "")

    def _endpoint_and_headers(self, model: str) -> tuple[str, Dict[str, str]]:
        headers = {"Content-Type": "application/json"}
        if model.endswith(":cloud"):
            if not self.allow_cloud:
                raise PermissionError(
                    f"Cloud model '{model}' blocked by local-first policy. "
                    "Set AUREN_ALLOW_OLLAMA_CLOUD=1 to opt in."
                )
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            return self.cloud_host, headers
        return self.local_host, headers

    def embed(self, text: str, model: str = "nomic-embed-text") -> List[float]:
        base_url, headers = self._endpoint_and_headers(model)
        payload = json.dumps({"model": model, "input": text}).encode("utf-8")
        req = urllib.request.Request(f"{base_url}/api/embed", data=payload, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["embeddings"][0]

    def chat(self, messages: List[Dict[str, str]], model: str = "llama3.2:3b") -> str:
        base_url, headers = self._endpoint_and_headers(model)
        payload = json.dumps({
            "model": model,
            "messages": messages,
            "stream": False,
        }).encode("utf-8")
        req = urllib.request.Request(f"{base_url}/api/chat", data=payload, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["message"]["content"]


class RagCoreEngine:
    def __init__(self, db_path: str, ollama: OllamaProvider, embed_model: str = "nomic-embed-text"):
        self.db_path = os.path.expanduser(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.ollama = ollama
        self.embed_model = embed_model
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS rag_chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    content_hash TEXT UNIQUE,
                    content TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    created_at REAL NOT NULL
                )
            """)

    def ingest(self, source: str, text: str, chunk_size: int = 600, overlap: int = 100) -> int:
        chunks = [
            text[i : i + chunk_size]
            for i in range(0, len(text), max(1, chunk_size - overlap))
        ]
        inserted = 0
        with sqlite3.connect(self.db_path) as conn:
            for chunk in chunks:
                c_hash = hashlib.sha256(f"{source}:{chunk}".encode("utf-8")).hexdigest()
                exists = conn.execute(
                    "SELECT 1 FROM rag_chunks WHERE content_hash = ?", (c_hash,)
                ).fetchone()
                if exists:
                    continue
                vec = self.ollama.embed(chunk, model=self.embed_model)
                conn.execute(
                    "INSERT INTO rag_chunks (source, content_hash, content, embedding, created_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (source, c_hash, chunk, json.dumps(vec), time.time()),
                )
                inserted += 1
        return inserted

    @staticmethod
    def _cosine(a: List[float], b: List[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
        return dot / norm if norm else 0.0

    def retrieve(self, query: str, top_k: int = 4) -> List[Dict[str, Any]]:
        q_vec = self.ollama.embed(query, model=self.embed_model)
        q_terms = set(query.lower().split())
        scored = []

        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT id, source, content, embedding, created_at FROM rag_chunks"
            ).fetchall()

        for row_id, source, content, emb_json, created_at in rows:
            vec = json.loads(emb_json)
            dense_score = self._cosine(q_vec, vec)
            c_terms = set(content.lower().split())
            lexical_score = len(q_terms & c_terms) / max(1, len(q_terms))
            hybrid_score = (0.75 * dense_score) + (0.25 * lexical_score)
            scored.append({
                "id": row_id,
                "source": source,
                "content": content,
                "relevance_score": round(hybrid_score, 4),
                "created_at": created_at,
            })

        scored.sort(key=lambda x: x["relevance_score"], reverse=True)
        return scored[:top_k]


class SephoriousDiscoveryEngine:
    TAXONOMY = (
        "Discovery",
        "Realization",
        "Insight",
        "Truth_Candidate",
        "Disclosure",
        "Exposure",
        "Unveiling",
        "Epiphany",
        "Breakthrough",
        "Illumination",
        "Awakening",
        "Uncovering",
        "Manifestation",
    )

    def __init__(self, db_path: str = "~/.auren/discoveries.db"):
        self.db_path = os.path.expanduser(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS discovery_stream (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trace_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    evidence_json TEXT NOT NULL,
                    novelty_score REAL NOT NULL,
                    created_at REAL NOT NULL
                )
            """)

    def synthesize_live(
        self,
        query: str,
        rag_hits: List[Dict[str, Any]],
        code_symbols: List[Dict[str, Any]],
        telemetry: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        trace_id = hashlib.sha256(f"{query}:{time.time()}".encode("utf-8")).hexdigest()[:12]
        events: List[Dict[str, Any]] = []

        if rag_hits and code_symbols:
            top_hit = rag_hits[0]
            if top_hit["relevance_score"] >= 0.55:
                events.append({
                    "trace_id": trace_id,
                    "category": "Breakthrough",
                    "summary": (
                        f"Cross-domain link found between '{top_hit['source']}' "
                        f"and {len(code_symbols)} repository symbol(s)."
                    ),
                    "evidence": {"rag_source": top_hit["source"], "symbols": code_symbols[:3]},
                    "novelty_score": round(min(1.0, top_hit["relevance_score"] + 0.15), 3),
                })

        if telemetry.get("drift_detected") or telemetry.get("tilt_safe") is False:
            events.append({
                "trace_id": trace_id,
                "category": "Exposure",
                "summary": "Live telemetry state diverges from nominal baseline.",
                "evidence": telemetry,
                "novelty_score": 0.92,
            })

        if not rag_hits or rag_hits[0]["relevance_score"] < 0.35:
            events.append({
                "trace_id": trace_id,
                "category": "Discovery",
                "summary": "Novel query topic detected with sparse prior memory coverage.",
                "evidence": {
                    "query": query,
                    "max_prior_relevance": rag_hits[0]["relevance_score"] if rag_hits else 0.0,
                },
                "novelty_score": 0.85,
            })

        if code_symbols and any(k in query.lower() for k in ("patch", "fix", "build", "audit")):
            events.append({
                "trace_id": trace_id,
                "category": "Manifestation",
                "summary": "Candidate code modification target identified for sandboxed self-patch.",
                "evidence": {"targets": [s.get("file") for s in code_symbols[:3]]},
                "novelty_score": 0.88,
            })

        with sqlite3.connect(self.db_path) as conn:
            for ev in events:
                conn.execute(
                    "INSERT INTO discovery_stream "
                    "(trace_id, category, summary, evidence_json, novelty_score, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        ev["trace_id"],
                        ev["category"],
                        ev["summary"],
                        json.dumps(ev["evidence"]),
                        ev["novelty_score"],
                        time.time(),
                    ),
                )
        return events


@dataclass
class DagNode:
    name: str
    fn: Callable[[Dict[str, Any]], Any]
    deps: List[str] = field(default_factory=list)


class DagOrchestrator:
    def __init__(self):
        self.nodes: Dict[str, DagNode] = {}

    def add_node(self, name: str, fn: Callable[[Dict[str, Any]], Any], deps: Optional[List[str]] = None):
        self.nodes[name] = DagNode(name=name, fn=fn, deps=deps if deps is not None else [])

    async def run(self, initial_context: Dict[str, Any]) -> Dict[str, Any]:
        context = dict(initial_context)
        completed = set()

        while len(completed) < len(self.nodes):
            ready = [
                node for name, node in self.nodes.items()
                if name not in completed and all(d in completed for d in node.deps)
            ]
            if not ready:
                raise RuntimeError("Cycle detected or missing dependency in DAG.")

            async def _exec(node: DagNode):
                res = node.fn(context)
                if asyncio.iscoroutine(res):
                    res = await res
                context[node.name] = res
                completed.add(node.name)

            await asyncio.gather(*[_exec(n) for n in ready])

        return context


async def execute_m28_discovery_dag(
    query: str,
    self_code_lookup_fn: Callable[[str], List[Dict[str, Any]]],
    telemetry_snapshot_fn: Callable[[], Dict[str, Any]],
    rag_db_path: str = "~/.auren/rag_index.db",
    discovery_db_path: str = "~/.auren/discoveries.db",
    use_cloud: bool = False,
) -> Dict[str, Any]:
    ollama = OllamaProvider(allow_cloud=use_cloud)
    rag = RagCoreEngine(db_path=rag_db_path, ollama=ollama)
    sephorious = SephoriousDiscoveryEngine(db_path=discovery_db_path)
    dag = DagOrchestrator()

    dag.add_node("rag_hits", lambda ctx: rag.retrieve(ctx["query"], top_k=4))
    dag.add_node("code_symbols", lambda ctx: self_code_lookup_fn(ctx["query"]))
    dag.add_node("telemetry", lambda ctx: telemetry_snapshot_fn())

    dag.add_node(
        "discoveries",
        lambda ctx: sephorious.synthesize_live(
            query=ctx["query"],
            rag_hits=ctx["rag_hits"],
            code_symbols=ctx["code_symbols"],
            telemetry=ctx["telemetry"],
        ),
        deps=["rag_hits", "code_symbols", "telemetry"],
    )

    def _generate_response(ctx: Dict[str, Any]) -> str:
        model = "gemma4:cloud" if use_cloud else os.getenv("LLM_MODEL", "llama3.2:3b")
        evidence_lines = [
            f"- [RAG | {h['source']} | rel={h['relevance_score']}]: {h['content'][:220]}"
            for h in ctx["rag_hits"]
        ]
        discovery_lines = [
            f"- [{d['category']} | novelty={d['novelty_score']}]: {d['summary']}"
            for d in ctx["discoveries"]
        ]
        prompt = (
            f"Retrieved Evidence:\n{chr(10).join(evidence_lines) or 'None'}\n\n"
            f"Real-Time Discoveries & Exposures:\n{chr(10).join(discovery_lines) or 'None'}\n\n"
            f"User Request: {ctx['query']}"
        )
        return ollama.chat(
            [
                {
                    "role": "system",
                    "content": (
                        "You are Auren. Synthesize answers strictly from retrieved evidence "
                        "and live discovery telemetry. Clearly label unverified hypotheses."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            model=model,
        )

    dag.add_node("response", _generate_response, deps=["discoveries"])
    result = await dag.run({"query": query})

    return {
        "answer": result["response"],
        "discoveries": result["discoveries"],
        "rag_evidence": result["rag_hits"],
        "code_symbols": result["code_symbols"],
        "telemetry": result["telemetry"],
    }
