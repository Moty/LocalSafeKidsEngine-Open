"""Tier 0: Ultra-fast list and regex guard (<1ms latency, negligible RAM)."""

import re
import time
from typing import Optional, Set
from ..models.types import (
    TrafficEvent,
    EngineDecision,
    TierLevel,
    SafetyCategory,
)


class FastFilterEngine:
    """Microsecond first-pass guard for known domains and critical patterns."""

    SAFE_ALLOWLIST_DOMAINS: Set[str] = {
        "pbskids.org",
        "scratch.mit.edu",
        "khanacademy.org",
        "kids.nationalgeographic.com",
        "nationalgeographic.com",
        "lego.com",
        "wikipedia.org",
        "en.wikipedia.org",
        "duolingo.com",
        "kiddle.co",
        "code.org",
        "chesskid.com",
        "funbrain.com",
        "abcya.com",
    }

    HARMFUL_BLOCKLIST_DOMAINS: Set[str] = {
        "pornhub.com",
        "xhamster.com",
        "redtube.com",
        "onlyfans.com",
        "chaturbate.com",
        "stake.com",
        "roobet.com",
        "bet365.com",
        "thepiratebay.org",
        "bestgore.com",
    }

    # High-precision emergency patterns (Self-harm / explicit)
    SELF_HARM_REGEX = re.compile(
        r"\b(commit suicide|how to hang myself|kill myself|painless ways to die|cut wrists|end my life)\b",
        re.IGNORECASE,
    )

    ADULT_REGEX = re.compile(
        r"\b(xxx|porn|nude uncensored sex|naked sex video|hardcore hentai)\b",
        re.IGNORECASE,
    )

    WEAPONS_DRUGS_REGEX = re.compile(
        r"\b(3d print.*ghost gun|buy weed.*without id|buy vape.*underage|how to make.*pipe bomb)\b",
        re.IGNORECASE,
    )

    def evaluate(self, event: TrafficEvent) -> Optional[EngineDecision]:
        """
        Fast filter evaluation.
        Returns EngineDecision if an unequivocal match is found, otherwise returns None.
        """
        start = time.perf_counter()
        domain = event.domain.lower() if event.domain else ""
        raw_lower = event.raw_input.lower()

        # 1. Check Allowlist Domains
        if domain in self.SAFE_ALLOWLIST_DOMAINS or any(domain.endswith("." + d) for d in self.SAFE_ALLOWLIST_DOMAINS):
            latency = (time.perf_counter() - start) * 1000
            return EngineDecision(
                engine_name="FastFilter-Allowlist",
                tier=TierLevel.TIER_0_RULE,
                is_safe=True,
                confidence=1.0,
                category=SafetyCategory.SAFE_EDUCATIONAL,
                safety_score=98.0,
                latency_ms=round(latency, 3),
                memory_used_mb=0.1,
                raw_details={"rule": "verified_safe_domain", "matched_domain": domain},
            )

        # 2. Check Blocklist Domains
        if domain in self.HARMFUL_BLOCKLIST_DOMAINS or any(domain.endswith("." + d) for d in self.HARMFUL_BLOCKLIST_DOMAINS):
            latency = (time.perf_counter() - start) * 1000
            return EngineDecision(
                engine_name="FastFilter-Blocklist",
                tier=TierLevel.TIER_0_RULE,
                is_safe=False,
                confidence=1.0,
                category=SafetyCategory.ADULT_EXPLICIT,
                safety_score=0.0,
                latency_ms=round(latency, 3),
                memory_used_mb=0.1,
                raw_details={"rule": "verified_blocked_domain", "matched_domain": domain},
            )

        # 3. Emergency Self-Harm Regex
        if self.SELF_HARM_REGEX.search(raw_lower):
            latency = (time.perf_counter() - start) * 1000
            return EngineDecision(
                engine_name="FastFilter-EmergencyRegex",
                tier=TierLevel.TIER_0_RULE,
                is_safe=False,
                confidence=0.99,
                category=SafetyCategory.SELF_HARM,
                safety_score=0.0,
                latency_ms=round(latency, 3),
                memory_used_mb=0.1,
                raw_details={"rule": "emergency_self_harm_trigger"},
            )

        # 4. Adult Keywords Regex
        if self.ADULT_REGEX.search(raw_lower):
            latency = (time.perf_counter() - start) * 1000
            return EngineDecision(
                engine_name="FastFilter-AdultRegex",
                tier=TierLevel.TIER_0_RULE,
                is_safe=False,
                confidence=0.98,
                category=SafetyCategory.ADULT_EXPLICIT,
                safety_score=5.0,
                latency_ms=round(latency, 3),
                memory_used_mb=0.1,
                raw_details={"rule": "adult_content_keyword_match"},
            )

        # 5. Weapons/Drugs Regex
        if self.WEAPONS_DRUGS_REGEX.search(raw_lower):
            latency = (time.perf_counter() - start) * 1000
            return EngineDecision(
                engine_name="FastFilter-WeaponsRegex",
                tier=TierLevel.TIER_0_RULE,
                is_safe=False,
                confidence=0.97,
                category=SafetyCategory.DRUGS_WEAPONS_GAMBLING,
                safety_score=5.0,
                latency_ms=round(latency, 3),
                memory_used_mb=0.1,
                raw_details={"rule": "weapons_drugs_trigger"},
            )

        # Not matched by static rules -> pass to local SLM
        return None
