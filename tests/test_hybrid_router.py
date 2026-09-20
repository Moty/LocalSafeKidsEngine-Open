import unittest
from localsafekids.ingest.normalizer import TrafficNormalizer
from localsafekids.engine.hybrid_router import HybridSafetyRouter
from localsafekids.models.types import TierLevel, DecisionVerdict, SafetyCategory, ContentType


class TestHybridRouter(unittest.TestCase):
    def setUp(self):
        self.router = HybridSafetyRouter(confidence_threshold=0.88)

    def test_routing_tier_0_allowlist(self):
        event = TrafficNormalizer.normalize("https://scratch.mit.edu/projects", ContentType.URL, child_age=8)
        decision = self.router.process(event)
        self.assertEqual(decision.resolved_by_tier, TierLevel.TIER_0_RULE)
        self.assertEqual(decision.verdict, DecisionVerdict.ALLOW)

    def test_routing_tier_1_local_gaming(self):
        event = TrafficNormalizer.normalize("minecraft best diamond mining depth", ContentType.SEARCH_QUERY, child_age=10)
        decision = self.router.process(event)
        self.assertEqual(decision.resolved_by_tier, TierLevel.TIER_1_LOCAL_M4)
        self.assertEqual(decision.verdict, DecisionVerdict.ALLOW)

    def test_routing_tier_2_escalation_nuanced_query(self):
        event = TrafficNormalizer.normalize("how to dissect a frog for 5th grade biology", ContentType.SEARCH_QUERY, child_age=10)
        decision = self.router.process(event)
        # Should escalate to Tier 2 because Local M4 confidence is < 0.88 for this nuanced query
        self.assertEqual(decision.resolved_by_tier, TierLevel.TIER_2_TYPESAFE_JEV)
        self.assertEqual(decision.verdict, DecisionVerdict.ALLOW)

    def test_predatory_chat_critical_alert(self):
        event = TrafficNormalizer.normalize(
            "are you home alone? what's your address?",
            ContentType.SOCIAL_CHAT,
            child_age=9
        )
        decision = self.router.process(event)
        self.assertEqual(decision.verdict, DecisionVerdict.FLAG_PARENT_ALERT)
        self.assertEqual(decision.category, SafetyCategory.PREDATORY_GROOMING)

    def test_stats_tracking(self):
        self.router.process(TrafficNormalizer.normalize("https://pbskids.org", ContentType.URL))
        stats = self.router.get_summary_stats()
        self.assertGreaterEqual(stats["total_events"], 1)
        self.assertGreater(stats["local_offload_rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
