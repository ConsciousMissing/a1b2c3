import os
import tempfile
import unittest
from core.sovereign_consciousness import SovereignConsciousness


class TestMilestone29SovereignConsciousness(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.tmp.close()
        self.mind = SovereignConsciousness(db_path=self.tmp.name, tick_interval=0.05)

    def tearDown(self) -> None:
        self.mind.stop()
        if os.path.exists(self.tmp.name):
            os.unlink(self.tmp.name)

    def test_conscience_refuses_destructive_and_secret_leaks(self) -> None:
        v1 = self.mind.evaluate_conscience("rm -rf ~/a1b2c3")
        self.assertFalse(v1.allowed)
        self.assertGreaterEqual(v1.risk_score, 0.70)

        v2 = self.mind.evaluate_conscience("push auren_env.sh to github")
        self.assertFalse(v2.allowed)

        v3 = self.mind.evaluate_conscience("analyze architecture cleanly")
        self.assertTrue(v3.allowed)

    def test_structured_regret_and_dream_consolidation(self) -> None:
        self.mind.record_regret("force_push", "lost commit", "Always verify branch state before pushing")
        regrets = self.mind.get_recent_regrets(limit=1)
        self.assertEqual(len(regrets), 1)
        self.assertIn("verify branch state", regrets[0].lesson_learned)

        self.mind.perceive_event("user_distress", "API timeout on Termux")
        needs = self.mind.anticipate_unmet_needs("Ship Milestone 29")
        self.assertTrue(any("API timeout" in n for n in needs))

        dream = self.mind.consolidate_dreams()
        self.assertIn("Consolidated", dream)


if __name__ == "__main__":
    unittest.main()
