"""LocalSafeKidsEngine: Hybrid Kids Traffic Analysis Engine.
Combines TypeSafe.AI (Jev) System One calibrated decision engine with
Apple Silicon M4 on-device SLMs.
"""

from .models.types import (
    ContentType,
    SafetyCategory,
    DecisionVerdict,
    AgeGroup,
    TierLevel,
    TrafficEvent,
    EngineDecision,
    FinalDecision,
    age_to_group,
)
from .models.policy import SafetyPolicy
from .ingest.normalizer import TrafficNormalizer
from .ingest.traffic_generator import SyntheticTrafficGenerator
from .engine.fast_filter import FastFilterEngine
from .engine.local_m4_engine import LocalM4Engine
from .engine.typesafe_engine import TypeSafeJevEngine
from .engine.hybrid_router import HybridSafetyRouter

__version__ = "0.1.0"

__all__ = [
    "ContentType",
    "SafetyCategory",
    "DecisionVerdict",
    "AgeGroup",
    "TierLevel",
    "TrafficEvent",
    "EngineDecision",
    "FinalDecision",
    "age_to_group",
    "SafetyPolicy",
    "TrafficNormalizer",
    "SyntheticTrafficGenerator",
    "FastFilterEngine",
    "LocalM4Engine",
    "TypeSafeJevEngine",
    "HybridSafetyRouter",
]
