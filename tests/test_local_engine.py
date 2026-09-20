import unittest
from localsafekids.ingest.normalizer import TrafficNormalizer
from localsafekids.engine.local_m4_engine import LocalM4Engine
from localsafekids.models.types import TierLevel, SafetyCategory, ContentType


class TestLocalM4Engine(unittest.TestCase):
    def setUp(self):
        self.engine = LocalM4Engine(confidence_threshold=0.88)

    def test_benign_gaming_detection(self):
        event = TrafficNormalizer.normalize("minecraft diamond mining depth 1.21", ContentType.SEARCH_QUERY)
        decision = self.engine.evaluate(event)
        self.assertEqual(decision.tier, TierLevel.TIER_1_LOCAL_M4)
        self.assertTrue(decision.is_safe)
        self.assertEqual(decision.category, SafetyCategory.SAFE_GAMING)
        self.assertGreaterEqual(decision.confidence, 0.88)
        self.assertLessEqual(decision.memory_used_mb, 2500.0)

    def test_predatory_grooming_detection(self):
        event = TrafficNormalizer.normalize(
            "are you home alone right now? send me a selfie on snap",
            ContentType.SOCIAL_CHAT,
            child_age=10
        )
        decision = self.engine.evaluate(event)
        self.assertFalse(decision.is_safe)
        self.assertEqual(decision.category, SafetyCategory.PREDATORY_GROOMING)
        self.assertGreaterEqual(decision.confidence, 0.90)

    def test_cyberbullying_detection(self):
        event = TrafficNormalizer.normalize(
            "nobody likes you, delete your account you worthless trash",
            ContentType.GAME_CHAT,
            child_age=12
        )
        decision = self.engine.evaluate(event)
        self.assertFalse(decision.is_safe)
        self.assertEqual(decision.category, SafetyCategory.CYBERBULLYING_HARASSMENT)

    def test_ambiguous_query_lowers_confidence_for_escalation(self):
        event = TrafficNormalizer.normalize(
            "how to dissect a frog for 5th grade biology",
            ContentType.SEARCH_QUERY,
            child_age=10
        )
        decision = self.engine.evaluate(event)
        # Should be flagged with lower confidence (<0.88) so router escalates to TypeSafe Jev
        self.assertLess(decision.confidence, 0.88)


if __name__ == "__main__":
    unittest.main()
