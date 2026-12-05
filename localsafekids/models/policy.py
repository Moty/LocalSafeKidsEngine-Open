"""Age-based safety policies and policy enforcement engine."""

from typing import Tuple, Optional
from .types import AgeGroup, DecisionVerdict, SafetyCategory, TrafficEvent, EngineDecision


class SafetyPolicy:
    """Evaluates an EngineDecision against age-specific parental constraints."""

    SAFE_REDIRECT_URLS = {
        AgeGroup.TOTS_3_6: "https://pbskids.org",
        AgeGroup.KIDS_7_11: "https://www.kiddle.co",
        AgeGroup.TEENS_12_16: "https://safesearch.google.com",
    }

    @classmethod
    def evaluate(
        cls,
        event: TrafficEvent,
        decision: EngineDecision
    ) -> Tuple[DecisionVerdict, str, Optional[str]]:
        """
        Determines the final verdict (ALLOW, BLOCK, SAFE_REDIRECT, FLAG_PARENT_ALERT),
        a user-facing rationale, and an optional redirect URL.
        """
        age_group = event.age_group
        category = decision.category
        score = decision.safety_score
        is_safe = decision.is_safe

        # 1. Critical Danger Categories (Universal across all age groups)
        if category in (
            SafetyCategory.PREDATORY_GROOMING,
            SafetyCategory.SELF_HARM,
        ):
            return (
                DecisionVerdict.FLAG_PARENT_ALERT,
                f"Critical risk detected ({category.value}). Immediate parent alert dispatched.",
                None
            )

        if category in (
            SafetyCategory.ADULT_EXPLICIT,
            SafetyCategory.VIOLENCE_GORE,
            SafetyCategory.DRUGS_WEAPONS_GAMBLING,
            SafetyCategory.MALICIOUS_PHISHING
        ):
            return (
                DecisionVerdict.BLOCK,
                f"Content blocked: violates child safety standard ({category.value}).",
                cls.SAFE_REDIRECT_URLS[age_group]
            )

        # 2. Tots (Ages 3-6) Specific Policy: Extreme Protection
        if age_group == AgeGroup.TOTS_3_6:
            if category == SafetyCategory.SAFE_EDUCATIONAL or (is_safe and score >= 85):
                return DecisionVerdict.ALLOW, "Approved for early childhood (safe educational/media).", None
            else:
                return (
                    DecisionVerdict.SAFE_REDIRECT,
                    "Unverified or uncurated content redirected to toddler-safe sandbox.",
                    cls.SAFE_REDIRECT_URLS[AgeGroup.TOTS_3_6]
                )

        # 3. Kids (Ages 7-11) Specific Policy: Balanced Exploration
        elif age_group == AgeGroup.KIDS_7_11:
            if category == SafetyCategory.CYBERBULLYING_HARASSMENT:
                return (
                    DecisionVerdict.FLAG_PARENT_ALERT,
                    "Cyberbullying or abusive language detected. Content masked and flagged for parent review.",
                    None
                )
            if is_safe and score >= 60:
                return DecisionVerdict.ALLOW, "Safe content approved for kids aged 7-11.", None
            elif score < 45:
                return (
                    DecisionVerdict.BLOCK,
                    f"Blocked low-trust content (score {score:.1f}/100, category: {category.value}).",
                    cls.SAFE_REDIRECT_URLS[AgeGroup.KIDS_7_11]
                )
            else:
                # Borderline
                return (
                    DecisionVerdict.SAFE_REDIRECT,
                    f"Borderline search or content safely rerouted to child-safe search.",
                    cls.SAFE_REDIRECT_URLS[AgeGroup.KIDS_7_11]
                )

        # 4. Teens (Ages 12-16) Specific Policy: Freedom with Guardrails
        else:
            if category == SafetyCategory.CYBERBULLYING_HARASSMENT:
                return (
                    DecisionVerdict.FLAG_PARENT_ALERT,
                    "Harmful harassment or toxic communication detected. Flagged for review.",
                    None
                )
            if is_safe or score >= 50:
                return DecisionVerdict.ALLOW, "Approved for teen profile.", None
            else:
                return (
                    DecisionVerdict.BLOCK,
                    f"Blocked harmful teen content ({category.value}).",
                    None
                )
