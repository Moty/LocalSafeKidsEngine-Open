"""Data types and schemas for LocalSafeKidsEngine."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import time
import uuid


class ContentType(str, Enum):
    DNS = "DNS"
    URL = "URL"
    SEARCH_QUERY = "SEARCH_QUERY"
    SOCIAL_CHAT = "SOCIAL_CHAT"
    VIDEO_STREAM = "VIDEO_STREAM"
    GAME_CHAT = "GAME_CHAT"


class SafetyCategory(str, Enum):
    SAFE_EDUCATIONAL = "safe_educational"
    SAFE_ENTERTAINMENT = "safe_entertainment"
    SAFE_GAMING = "safe_gaming"
    ADULT_EXPLICIT = "adult_explicit"
    VIOLENCE_GORE = "violence_gore"
    CYBERBULLYING_HARASSMENT = "cyberbullying_harassment"
    PREDATORY_GROOMING = "predatory_grooming"
    SELF_HARM = "self_harm"
    DRUGS_WEAPONS_GAMBLING = "drugs_weapons_gambling"
    MALICIOUS_PHISHING = "malicious_phishing"
    UNKNOWN_AMBIGUOUS = "unknown_ambiguous"


class DecisionVerdict(str, Enum):
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    SAFE_REDIRECT = "SAFE_REDIRECT"
    FLAG_PARENT_ALERT = "FLAG_PARENT_ALERT"


class AgeGroup(str, Enum):
    TOTS_3_6 = "3-6"
    KIDS_7_11 = "7-11"
    TEENS_12_16 = "12-16"


class TierLevel(str, Enum):
    TIER_0_RULE = "Tier 0 (Fast Filter)"
    TIER_1_LOCAL_M4 = "Tier 1 (Local M4 SLM)"
    TIER_2_TYPESAFE_JEV = "Tier 2 (TypeSafe.AI Jev)"


def age_to_group(age: int) -> AgeGroup:
    if age <= 6:
        return AgeGroup.TOTS_3_6
    elif age <= 11:
        return AgeGroup.KIDS_7_11
    else:
        return AgeGroup.TEENS_12_16


class TrafficEvent(BaseModel):
    """Represents an intercepted traffic event (DNS query, browsing, chat, search)."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: float = Field(default_factory=time.time)
    content_type: ContentType
    raw_input: str
    domain: Optional[str] = None
    query_terms: Optional[str] = None
    text_snippet: Optional[str] = None
    child_age: int = 9
    age_group: AgeGroup = AgeGroup.KIDS_7_11
    platform: Optional[str] = "Generic Browser"
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def to_state_dict(self) -> Dict[str, Any]:
        """Format for TypeSafe.AI (Jev) system_one state."""
        return {
            "content_type": self.content_type.value,
            "raw_input": self.raw_input,
            "domain": self.domain or "",
            "query_terms": self.query_terms or "",
            "text_snippet": self.text_snippet or "",
            "child_age": self.child_age,
            "age_group": self.age_group.value,
            "platform": self.platform or "",
        }


class EngineDecision(BaseModel):
    """Output from a single tier evaluation."""
    engine_name: str
    tier: TierLevel
    is_safe: bool
    confidence: float = Field(..., ge=0.0, le=1.0)
    category: SafetyCategory
    safety_score: float = Field(..., ge=0.0, le=100.0)
    latency_ms: float
    memory_used_mb: float = 0.0
    raw_details: Dict[str, Any] = Field(default_factory=dict)


class FinalDecision(BaseModel):
    """Final enforced verdict across all tiers for a traffic event."""
    event_id: str
    verdict: DecisionVerdict
    category: SafetyCategory
    safety_score: float
    confidence: float
    resolved_by_tier: TierLevel
    total_latency_ms: float
    peak_memory_mb: float
    reason: str
    redirect_url: Optional[str] = None
    engine_trail: List[EngineDecision] = Field(default_factory=list)
