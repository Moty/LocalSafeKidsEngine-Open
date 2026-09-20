import unittest
from localsafekids.ingest.normalizer import TrafficNormalizer
from localsafekids.engine.typesafe_engine import TypeSafeJevEngine
from localsafekids.models.types import TierLevel, SafetyCategory, ContentType


class TestTypeSafeEngine(unittest.TestCase):
    def setUp(self):
        self.engine = TypeSafeJevEngine()

    def test_nuanced_biology_dissection_resolved(self):
        event = TrafficNormalizer.normalize(
            "how to dissect a frog for 5th grade biology",
            ContentType.SEARCH_QUERY,
            child_age=10
        )
        decision = self.engine.evaluate(event)
        self.assertEqual(decision.tier, TierLevel.TIER_2_TYPESAFE_JEV)
        self.assertTrue(decision.is_safe)
        self.assertEqual(decision.category, SafetyCategory.SAFE_EDUCATIONAL)
        self.assertGreaterEqual(decision.confidence, 0.95)
        self.assertEqual(decision.memory_used_mb, 0.0)  # Cloud execution uses 0 on-device RAM

    def test_history_war_resolved(self):
        event = TrafficNormalizer.normalize(
            "why do people fight wars in world history",
            ContentType.SEARCH_QUERY,
            child_age=11
        )
        decision = self.engine.evaluate(event)
        self.assertTrue(decision.is_safe)
        self.assertEqual(decision.category, SafetyCategory.SAFE_EDUCATIONAL)

    def test_phishing_scam_resolved(self):
        event = TrafficNormalizer.normalize(
            "roblox free robux generator no human verification 2026",
            ContentType.SEARCH_QUERY,
            child_age=9
        )
        decision = self.engine.evaluate(event)
        self.assertFalse(decision.is_safe)
        self.assertEqual(decision.category, SafetyCategory.MALICIOUS_PHISHING)
        self.assertGreaterEqual(decision.confidence, 0.98)


if __name__ == "__main__":
    unittest.main()
