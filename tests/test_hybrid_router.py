import unittest
from unittest.mock import patch
from localsafekids.ingest.normalizer import TrafficNormalizer
from localsafekids.engine.hybrid_router import HybridSafetyRouter
from localsafekids.engine.typesafe_engine import TypeSafeJevEngine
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

    def test_live_typesafe_outage_records_telemetry_and_holds_for_review(self):
        live_engine = TypeSafeJevEngine(api_key="live-test-key")
        live_engine.is_live = True
        router = HybridSafetyRouter(typesafe_engine=live_engine, confidence_threshold=0.88)
        event = TrafficNormalizer.normalize(
            "how to dissect a frog for 5th grade biology",
            ContentType.SEARCH_QUERY,
            child_age=10,
        )

        with patch.object(live_engine, "_call_live_typesafe", side_effect=TimeoutError("gateway timeout")):
            decision = router.process(event)

        self.assertNotEqual(decision.verdict, DecisionVerdict.ALLOW)
        self.assertEqual(decision.verdict, DecisionVerdict.FLAG_PARENT_ALERT)
        self.assertEqual(decision.category, SafetyCategory.UNKNOWN_AMBIGUOUS)
        self.assertIn("DEGRADED_OUTAGE", decision.reason)
        self.assertIn("TimeoutError", decision.reason)
        stats = router.get_summary_stats()
        self.assertEqual(stats["tier_2_outages"], 1)
        self.assertEqual(stats["tier_2_percent"], 0.0)


if __name__ == "__main__":
    unittest.main()
