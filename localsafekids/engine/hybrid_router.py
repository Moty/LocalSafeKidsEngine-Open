"""Hybrid Router: Coordinates Tier 0 (Rules), Tier 1 (Local M4 SLM), and Tier 2 (TypeSafe.AI Jev)."""

import time
from typing import Any, Optional, List, Dict
from ..models.types import (
    TrafficEvent,
    EngineDecision,
    FinalDecision,
    TierLevel,
    DecisionVerdict,
)
from ..models.policy import SafetyPolicy
from .fast_filter import FastFilterEngine
from .local_m4_engine import LocalM4Engine
from .typesafe_engine import TypeSafeJevEngine


class HybridSafetyRouter:
    """
    Orchestrates multi-tier kids traffic inspection.
    Balances ultra-low latency, 100% on-device privacy on Mac Mini M4,
    and TypeSafe.AI Jev's frontier decision calibration when needed.
    """

    def __init__(
        self,
        local_engine: Optional[LocalM4Engine] = None,
        typesafe_engine: Optional[TypeSafeJevEngine] = None,
        confidence_threshold: float = 0.88,
    ):
        self.fast_filter = FastFilterEngine()
        self.local_engine = local_engine or LocalM4Engine(confidence_threshold=confidence_threshold)
        self.typesafe_engine = typesafe_engine or TypeSafeJevEngine()
        self.confidence_threshold = confidence_threshold

        # Performance and Routing Statistics
        self.stats = {
            "total_processed": 0,
            "tier_0_resolved": 0,
            "tier_1_resolved": 0,
            "tier_2_resolved": 0,
            "tier_2_outages": 0,
            "total_latency_ms": 0.0,
            "cost_saved_cents": 0.0,
        }

    def process(self, event: TrafficEvent) -> FinalDecision:
        """
        Inspects an intercepted kids traffic event across the hybrid tiers.
        """
        start_time = time.perf_counter()
        engine_trail: List[EngineDecision] = []
        resolved_tier: TierLevel
        chosen_decision: EngineDecision
        peak_memory = 0.0

        self.stats["total_processed"] += 1

        # -------------------------------------------------------------
        # TIER 0: Fast Filter (Domain list & critical regex guard)
        # -------------------------------------------------------------
        t0_decision = self.fast_filter.evaluate(event)
        if t0_decision is not None:
            engine_trail.append(t0_decision)
            chosen_decision = t0_decision
            resolved_tier = TierLevel.TIER_0_RULE
            peak_memory = max(peak_memory, t0_decision.memory_used_mb)
            self.stats["tier_0_resolved"] += 1
            # Saved cloud API cost
            self.stats["cost_saved_cents"] += 0.005
        else:
            # ---------------------------------------------------------
            # TIER 1: Apple Silicon M4 Local SLM Engine
            # ---------------------------------------------------------
            t1_decision = self.local_engine.evaluate(event)
            engine_trail.append(t1_decision)
            peak_memory = max(peak_memory, t1_decision.memory_used_mb)

            # Check if local model has high enough confidence to finalize on-device
            if t1_decision.confidence >= self.confidence_threshold:
                chosen_decision = t1_decision
                resolved_tier = TierLevel.TIER_1_LOCAL_M4
                self.stats["tier_1_resolved"] += 1
                self.stats["cost_saved_cents"] += 0.005
            else:
                # -----------------------------------------------------
                # TIER 2: Escalation to TypeSafe.AI (Jev) System One
                # -----------------------------------------------------
                t2_decision = self.typesafe_engine.evaluate(event)
                engine_trail.append(t2_decision)
                chosen_decision = t2_decision
                resolved_tier = TierLevel.TIER_2_TYPESAFE_JEV
                t2_details = getattr(t2_decision, "raw_details", None) or {}
                if t2_details.get("degraded_mode"):
                    self.stats["tier_2_outages"] += 1
                else:
                    self.stats["tier_2_resolved"] += 1

        # -------------------------------------------------------------
        # POLICY ENGINE: Age-based enforcement & action determination
        # -------------------------------------------------------------
        verdict, reason, redirect_url = SafetyPolicy.evaluate(event, chosen_decision)
        chosen_details = getattr(chosen_decision, "raw_details", None) or {}
        if chosen_details.get("degraded_mode"):
            verdict = DecisionVerdict.FLAG_PARENT_ALERT
            redirect_url = None
            error_type = chosen_details.get("error_type", "ProviderError")
            reason = f"DEGRADED_OUTAGE (hold_for_review, {error_type}): Live moderation unavailable; held for parent review."

        total_latency = (time.perf_counter() - start_time) * 1000
        self.stats["total_latency_ms"] += total_latency

        return FinalDecision(
            event_id=event.id,
            verdict=verdict,
            category=chosen_decision.category,
            safety_score=chosen_decision.safety_score,
            confidence=chosen_decision.confidence,
            resolved_by_tier=resolved_tier,
            total_latency_ms=round(total_latency, 2),
            peak_memory_mb=round(peak_memory, 1),
            reason=reason,
            redirect_url=redirect_url,
            engine_trail=engine_trail,
        )

    def get_summary_stats(self) -> Dict[str, Any]:
        """Returns aggregate operational statistics."""
        total = max(1, self.stats["total_processed"])
        avg_latency = self.stats["total_latency_ms"] / total
        return {
            "total_events": self.stats["total_processed"],
            "tier_0_percent": round((self.stats["tier_0_resolved"] / total) * 100, 1),
            "tier_1_percent": round((self.stats["tier_1_resolved"] / total) * 100, 1),
            "tier_2_percent": round((self.stats["tier_2_resolved"] / total) * 100, 1),
            "tier_2_outages": self.stats["tier_2_outages"],
            "local_offload_rate": round(((self.stats["tier_0_resolved"] + self.stats["tier_1_resolved"]) / total) * 100, 1),
            "avg_latency_ms": round(avg_latency, 2),
            "estimated_cost_savings_cents": round(self.stats["cost_saved_cents"], 2),
        }
