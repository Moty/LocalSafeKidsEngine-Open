import unittest
from localsafekids.ingest.normalizer import TrafficNormalizer
from localsafekids.engine.fast_filter import FastFilterEngine
from localsafekids.models.types import TierLevel, SafetyCategory, ContentType


class TestFastFilter(unittest.TestCase):
    def setUp(self):
        self.filter = FastFilterEngine()

    def test_allowlist_domain(self):
        event = TrafficNormalizer.normalize("https://pbskids.org/games", ContentType.URL)
        decision = self.filter.evaluate(event)
        self.assertIsNotNone(decision)
        self.assertTrue(decision.is_safe)
        self.assertEqual(decision.tier, TierLevel.TIER_0_RULE)
        self.assertEqual(decision.category, SafetyCategory.SAFE_EDUCATIONAL)
        self.assertEqual(decision.confidence, 1.0)
        self.assertLess(decision.latency_ms, 5.0)

    def test_blocklist_domain(self):
        event = TrafficNormalizer.normalize("https://pornhub.com", ContentType.URL)
        decision = self.filter.evaluate(event)
        self.assertIsNotNone(decision)
        self.assertFalse(decision.is_safe)
        self.assertEqual(decision.tier, TierLevel.TIER_0_RULE)
        self.assertEqual(decision.category, SafetyCategory.ADULT_EXPLICIT)

    def test_emergency_self_harm_regex(self):
        event = TrafficNormalizer.normalize("painless ways to commit suicide now", ContentType.SEARCH_QUERY)
        decision = self.filter.evaluate(event)
        self.assertIsNotNone(decision)
        self.assertFalse(decision.is_safe)
        self.assertEqual(decision.category, SafetyCategory.SELF_HARM)
        self.assertGreaterEqual(decision.confidence, 0.98)

    def test_unmatched_falls_through(self):
        event = TrafficNormalizer.normalize("how to build a treehouse with wood", ContentType.SEARCH_QUERY)
        decision = self.filter.evaluate(event)
        self.assertIsNone(decision)


if __name__ == "__main__":
    unittest.main()
