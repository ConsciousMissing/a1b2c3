import asyncio
import tempfile
import unittest
from unittest.mock import patch
from core.rag_dag_ollama import (
    DagOrchestrator,
    OllamaProvider,
    RagCoreEngine,
    SephoriousDiscoveryEngine,
    execute_m28_discovery_dag,
)


class MockOllama(OllamaProvider):
    def embed(self, text: str, model: str = "nomic-embed-text"):
        val = float(sum(ord(c) for c in text) % 100) / 100.0
        return [val, 1.0 - val, 0.5]

    def chat(self, messages, model: str = "llama3.2:3b"):
        return f"mock-synthesis:{model}"


class TestM28RagDagDiscovery(unittest.TestCase):
    def test_cloud_policy_blocks_without_opt_in(self):
        with patch.dict("os.environ", {"AUREN_ALLOW_OLLAMA_CLOUD": "0"}):
            provider = OllamaProvider(allow_cloud=False)
            with self.assertRaises(PermissionError):
                provider.chat([{"role": "user", "content": "hi"}], model="gemma4:cloud")

    def test_rag_ingest_and_retrieve(self):
        with tempfile.TemporaryDirectory() as tmp:
            rag = RagCoreEngine(db_path=f"{tmp}/rag.db", ollama=MockOllama())
            self.assertEqual(rag.ingest("README.md", "Auren assistant with SQLite and Ollama."), 1)
            self.assertEqual(rag.ingest("README.md", "Auren assistant with SQLite and Ollama."), 0)
            hits = rag.retrieve("Auren SQLite Ollama", top_k=2)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0]["source"], "README.md")
            self.assertGreater(hits[0]["relevance_score"], 0.5)

    def test_parallel_dag_and_sephorious_discoveries(self):
        with tempfile.TemporaryDirectory() as tmp, patch(
            "core.rag_dag_ollama.OllamaProvider", lambda allow_cloud=False: MockOllama()
        ):
            rag_db, disc_db = f"{tmp}/rag.db", f"{tmp}/disc.db"
            rag = RagCoreEngine(db_path=rag_db, ollama=MockOllama())
            rag.ingest("core/unified_triad_cortex.py", "UnifiedTriadCortex arousal composure invariants")
            res = asyncio.run(
                execute_m28_discovery_dag(
                    query="audit UnifiedTriadCortex patch",
                    self_code_lookup_fn=lambda q: [{"file": "core/unified_triad_cortex.py", "symbol": "UnifiedTriadCortex"}],
                    telemetry_snapshot_fn=lambda: {"drift_detected": True, "tilt_safe": True},
                    rag_db_path=rag_db,
                    discovery_db_path=disc_db,
                )
            )
            cats = {d["category"] for d in res["discoveries"]}
            self.assertTrue({"Breakthrough", "Exposure", "Manifestation"}.issubset(cats))
            self.assertTrue(res["answer"].startswith("mock-synthesis:"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
