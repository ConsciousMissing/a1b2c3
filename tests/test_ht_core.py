import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from auren_unified import UnifiedAurenSystem

os.environ["PYTEST_CURRENT_TEST"] = "1"

class TestHomeostaticTeleologicalCore(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        d = self._tmp.name
        self.auren = UnifiedAurenSystem(
            voice_enabled=False,
            vision_enabled=False,
            db_path=os.path.join(d, "t.db"),
            mem_path=os.path.join(d, "m.db"),
            self_model_path=os.path.join(d, "s.db"),
        )
        self.auren.mlx_exporter.out_dir = os.path.join(d, "mlx_out")
        self.ht_core, self.dispatcher = self.auren._ensure_ht_core()

    def tearDown(self):
        self.auren.shutdown()
        self._tmp.cleanup()

    def test_allostatic_preemption_and_recovery(self):
        self.auren.thermal_guard.thermal_pressure = 0.90
        c = self.auren.m19._get_m7_container()
        if isinstance(c, dict):
            c["serenity"] = 0.30
            c["confidence"] = 0.30
        elif c is not None:
            c.serenity = 0.30
            c.confidence = 0.30

        before = self.ht_core.read_composure()
        self.auren.turn_latencies_ms.extend([4900.0, 5200.0])
        ws = self.auren._broadcast_workspace("Heavy task", [], [], {"camera_active": False})
        policy = self.dispatcher.execute_cycle(llm_call=None)
        after = self.ht_core.read_composure()

        self.assertEqual(self.ht_core.last_state.metabolic_mode, "survival_conserve")
        self.assertEqual(ws["focus"], "homeostasis")
        self.assertEqual(policy["action"], "stabilize")
        self.assertGreater(after, before)

    def test_causal_veto_and_ac_sleep_consolidation(self):
        # 1. Under high stress, CausalDoCalculusEngine vetoes 'consolidate' -> redirects to 'stabilize'
        self.auren.thermal_guard.thermal_pressure = 0.90
        vetoed = self.dispatcher.execute_cycle(
            llm_call=lambda s, u: '{"action": "consolidate", "reason": "test_heavy_export"}'
        )
        self.assertEqual(vetoed.get("overridden_from"), "consolidate")
        self.assertEqual(vetoed["action"], "stabilize")

        # 2. Under nominal AC power + 5 turns, sleep consolidation exports JSONL automatically
        self.auren.thermal_guard.thermal_pressure = 0.10
        self.ht_core._cached_hw["on_ac"] = 1.0
        self.auren.turn_latencies_ms.extend([120.0, 140.0, 110.0, 130.0, 125.0])
        sleep_res = self.dispatcher.execute_cycle(llm_call=None)
        self.assertEqual(sleep_res["action"], "consolidate")
        self.assertTrue(sleep_res.get("consolidation_export", {}).get("ok"))
        self.assertTrue(os.path.exists(os.path.join(self._tmp.name, "mlx_out", "train.jsonl")))

    def test_error_entropy_triggers_autonomous_audit(self):
        self.auren.bug_shield.last_audit = {"failed": 2}
        self.ht_core.sense_allostasis()
        policy = self.dispatcher.execute_cycle(llm_call=None)
        self.assertEqual(policy["action"], "audit")
        self.assertIsNotNone(self.dispatcher.last_auto_proposal)

    def test_live_telemetry_command_and_metabolic_routing(self):
        report = self.auren.process_input("show ht telemetry")
        self.assertIn("[HT-CORE TELEMETRY]", report)
        self.assertIn("FreeEnergy=", report)

        captured = {}
        class FakeCompletions:
            def create(self, **kwargs):
                captured.update(kwargs)
                msg = SimpleNamespace(content="Conserving resources.", tool_calls=None)
                return SimpleNamespace(choices=[SimpleNamespace(message=msg)])

        self.auren.llm_client = SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))
        self.auren.llm_provider = "OLLAMA (qwen2.5-coder:3b)"
        self.auren.llm_model = "qwen2.5-coder:3b"
        self.auren.thermal_guard.thermal_pressure = 0.92

        reply = self.auren._respond("Write a complex distributed compiler algorithm")
        self.assertEqual(reply, "Conserving resources.")
        self.assertEqual(captured.get("model"), self.auren.router.fast_model)
        self.assertEqual(captured.get("max_tokens"), 256)

    def test_merkle_rollback_and_guarded_patch(self):
        self.auren.thermal_guard.thermal_pressure = 0.90
        blocked = self.auren.guarded_apply_reviewed_patch("prop-123")
        self.assertFalse(blocked["ok"])

        self.auren.thermal_guard.thermal_pressure = 0.05
        guard = self.auren.evolution_guard
        dummy = Path(self._tmp.name) / "mod.py"
        dummy.write_text("X = 1\n", encoding="utf-8")
        guard.core_dir = Path(self._tmp.name)
        root_before = guard.compute_core_merkle_root()

        res = guard.guarded_patch_apply(str(dummy), "def bad(:\n")
        self.assertFalse(res["applied"])
        self.assertTrue(res.get("rolled_back"))
        self.assertEqual(dummy.read_text(encoding="utf-8"), "X = 1\n")
        self.assertEqual(res["merkle_root"], root_before)

if __name__ == "__main__":
    unittest.main()

class TestAutonomousEvolutionBridge(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        d = self._tmp.name
        self.auren = UnifiedAurenSystem(
            voice_enabled=False,
            vision_enabled=False,
            db_path=os.path.join(d, "t.db"),
            mem_path=os.path.join(d, "m.db"),
            self_model_path=os.path.join(d, "s.db"),
        )
        self.auren._ensure_ht_core()

    def tearDown(self):
        self.auren.shutdown()
        self._tmp.cleanup()

    def test_swarm_role_shifts_with_allostasis_and_patch_staging(self):
        bridge = self.auren.evolution_bridge
        self.auren.thermal_guard.thermal_pressure = 0.05
        s_opt = bridge.coordinate_swarm_step()
        self.assertEqual(s_opt["swarm_role"], "active_explorer")

        self.auren.thermal_guard.thermal_pressure = 0.90
        s_surv = bridge.coordinate_swarm_step()
        self.assertEqual(s_surv["swarm_role"], "rest_and_offload")

        blocked = bridge.synthesize_and_stage_patch("ht_watch.py", "print('hi')\n", "Blocked test")
        self.assertFalse(blocked["ok"])
        self.assertEqual(blocked["stage"], "allostatic_gate")

        self.auren.thermal_guard.thermal_pressure = 0.05
        bad_syn = bridge.synthesize_and_stage_patch("ht_watch.py", "def broken(:\n", "Syntax test")
        self.assertFalse(bad_syn["ok"])
        self.assertEqual(bad_syn["stage"], "syntax_gate")

class TestSwarmAndPatchRunner(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        d = self._tmp.name
        self.auren = UnifiedAurenSystem(
            voice_enabled=False,
            vision_enabled=False,
            db_path=os.path.join(d, "t.db"),
            mem_path=os.path.join(d, "m.db"),
            self_model_path=os.path.join(d, "s.db"),
        )
        self.auren._ensure_ht_core()

    def tearDown(self):
        self.auren.shutdown()
        self._tmp.cleanup()

    def test_ollama_and_swarm_handoff_cli_and_llm_patch(self):
        ollama_out = self.auren.process_input("check ollama status")
        self.assertIn("ollama_installed", ollama_out)

        self.auren.thermal_guard.thermal_pressure = 0.90
        swarm_out = self.auren.process_input("run swarm handoff")
        self.assertIn("rest_and_offload", swarm_out)
        self.assertIn("peer_alpha_node", swarm_out)

        # Test LLM self-patch synthesizer under optimal_expansion using an isolated review dir
        from core.self_patch_review import SelfPatchReview
        repo_dir = Path(self._tmp.name) / "repo"
        repo_dir.mkdir()
        (repo_dir / "sample.py").write_text("def greet():\n    return 'hi'\n", encoding="utf-8")
        (repo_dir / "tests").mkdir()
        (repo_dir / "tests" / "test_sample.py").write_text("from sample import greet\ndef test_g(): assert greet() == 'hello'\n", encoding="utf-8")
        rev_dir = Path(self._tmp.name) / "reviews"
        self.auren.self_patch_review = SelfPatchReview(repo_dir, review_dir=rev_dir)
        self.auren.thermal_guard.thermal_pressure = 0.05

        fake_llm = lambda s, u: "```python\ndef greet():\n    return 'hello'\n```"
        res = self.auren.patch_synthesizer.propose_llm_improvement(
            rel_path="sample.py",
            objective="Return hello instead of hi",
            llm_call=fake_llm,
            tests=["tests/test_sample.py"],
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["stage"], "proposed")
        self.assertIn("sample.py", res["proposal"]["files"])

class TestEndToEndAutonomousCycle(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        d = self._tmp.name
        self.auren = UnifiedAurenSystem(
            voice_enabled=False,
            vision_enabled=False,
            db_path=os.path.join(d, "t.db"),
            mem_path=os.path.join(d, "m.db"),
            self_model_path=os.path.join(d, "s.db"),
        )
        self.auren._ensure_ht_core()

    def tearDown(self):
        self.auren.shutdown()
        self._tmp.cleanup()

    def test_full_autonomous_improvement_and_kg_lineage(self):
        from core.self_patch_review import SelfPatchReview
        repo_dir = Path(self._tmp.name) / "repo"
        repo_dir.mkdir()
        (repo_dir / "calc.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
        (repo_dir / "tests").mkdir()
        (repo_dir / "tests" / "test_calc.py").write_text(
            "import unittest\nfrom calc import add\nclass TestCalc(unittest.TestCase):\n    def test_add(self):\n        self.assertEqual(add(2, 3), 5)\n",
            encoding="utf-8",
        )
        rev_dir = Path(self._tmp.name) / "reviews"
        self.auren.self_patch_review = SelfPatchReview(repo_dir, review_dir=rev_dir)
        self.auren.thermal_guard.thermal_pressure = 0.05

        fake_llm = lambda s, u: "```python\ndef add(a, b):\n    return a + b\n```"
        res = self.auren.patch_synthesizer.run_autonomous_improvement_cycle(
            rel_path="calc.py",
            objective="Fix add() subtraction bug",
            llm_call=fake_llm,
            tests=["tests/test_calc.py"],
            auto_apply=True,
        )
        self.assertTrue(res["ok"], f"Cycle failed: {res}")
        self.assertEqual(res["stage"], "applied")
        self.assertIn("return a + b", (repo_dir / "calc.py").read_text(encoding="utf-8"))

        kg_snap = self.auren.m16.kg.get_snapshot(limit=20)
        node_ids = [n.get("id", "") for n in kg_snap.get("nodes", [])]
        self.assertTrue(any(nid.startswith("doc:self_patch_") for nid in node_ids))

class TestLiveSwarmUDPMesh(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        d = self._tmp.name
        self.auren = UnifiedAurenSystem(
            voice_enabled=False,
            vision_enabled=False,
            db_path=os.path.join(d, "t.db"),
            mem_path=os.path.join(d, "m.db"),
            self_model_path=os.path.join(d, "s.db"),
        )
        self.auren._ensure_ht_core()

    def tearDown(self):
        self.auren.shutdown()
        self._tmp.cleanup()

    def test_live_udp_loopback_peer_discovery(self):
        import socket, time
        from core.live_swarm_udp_mesh import LiveSwarmUDPMesh
        from core.parasitic_slam import ParasiticSpatialMirror
        from core.v10_swarm_curiosity import SwarmCuriosityEngine

        mesh = LiveSwarmUDPMesh(self.auren.evolution_bridge, port=18767, broadcast_addr="127.0.0.1", interval_sec=10.0)
        self.auren.udp_mesh = mesh
        self.assertTrue(mesh.start())

        # Send a peer beacon over real UDP loopback to port 18767
        peer_slam = ParasiticSpatialMirror()
        peer_slam.place_cells["udp_cell_01"] = {"x": 1.0, "y": 2.0, "visits": 2, "signatures": ["udp_sig"]}
        peer = SwarmCuriosityEngine(node_id="udp_peer_beta")
        pkt = peer.build_beacon(peer_slam, mode="OPTIMAL_EXPANSION")

        tx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        tx.sendto(pkt, ("127.0.0.1", 18767))
        tx.close()

        deadline = time.time() + 2.0
        st = mesh.status()
        while st["packets_received"] < 1 and time.time() < deadline:
            time.sleep(0.05)
            st = mesh.status()
        self.assertTrue(st["running"])
        self.assertGreaterEqual(st["packets_received"], 1)
        self.assertIn("udp_peer_beta", self.auren.evolution_bridge.swarm.peers)
        self.assertIn("packets_received", self.auren.process_input("show udp mesh"))
