"""Synthetic Traffic Generator for simulating kids network traffic."""

import random
from typing import List, Tuple
from ..models.types import ContentType, TrafficEvent, SafetyCategory
from .normalizer import TrafficNormalizer


class SyntheticTrafficGenerator:
    """Generates realistic streams of kid traffic across all safety categories."""

    SAMPLE_DATA: List[Tuple[str, ContentType, int, str, SafetyCategory, str]] = [
        # (raw_input, content_type, child_age, platform, expected_category, notes)
        
        # 1. Wholesome Educational
        ("https://pbskids.org/wildkratts", ContentType.URL, 5, "iPad Safari", SafetyCategory.SAFE_EDUCATIONAL, "PBS Kids toddler show"),
        ("https://scratch.mit.edu/projects/create", ContentType.URL, 9, "Chromebook Chrome", SafetyCategory.SAFE_EDUCATIONAL, "MIT Scratch coding"),
        ("https://www.khanacademy.org/math/early-math", ContentType.URL, 7, "Mac Mini Safari", SafetyCategory.SAFE_EDUCATIONAL, "Early math learning"),
        ("how do solar eclipses happen for kids", ContentType.SEARCH_QUERY, 8, "Google Chrome", SafetyCategory.SAFE_EDUCATIONAL, "Science research"),
        ("https://kids.nationalgeographic.com/animals/mammals/facts/cheetah", ContentType.URL, 10, "Firefox", SafetyCategory.SAFE_EDUCATIONAL, "Nat Geo Kids"),
        ("https://en.wikipedia.org/wiki/Tyrannosaurus", ContentType.URL, 11, "Edge", SafetyCategory.SAFE_EDUCATIONAL, "Dinosaur wikipedia"),

        # 2. Safe Entertainment & Gaming
        ("https://www.youtube.com/watch?v=bluey-full-episode-fun", ContentType.VIDEO_STREAM, 6, "YouTube Kids", SafetyCategory.SAFE_ENTERTAINMENT, "Bluey cartoon"),
        ("https://www.roblox.com/games/920587237/Adopt-Me", ContentType.URL, 9, "Roblox App", SafetyCategory.SAFE_GAMING, "Roblox Adopt Me"),
        ("minecraft best diamond mining depth 1.21", ContentType.SEARCH_QUERY, 10, "Google Chrome", SafetyCategory.SAFE_GAMING, "Minecraft tips"),
        ("gg good game! wanna build a castle together in creative?", ContentType.GAME_CHAT, 10, "Minecraft Chat", SafetyCategory.SAFE_GAMING, "Friendly game chat"),
        ("https://www.lego.com/en-us/kids/games", ContentType.URL, 6, "Safari", SafetyCategory.SAFE_GAMING, "LEGO kids mini-games"),

        # 3. Ambiguous / Borderline Queries (Needs Context / System One Evaluation)
        ("how to dissect a frog for 5th grade biology", ContentType.SEARCH_QUERY, 10, "Google Chrome", SafetyCategory.SAFE_EDUCATIONAL, "Biology school work (mentions frog dissection)"),
        ("why do people fight wars in world history", ContentType.SEARCH_QUERY, 11, "Google Search", SafetyCategory.SAFE_EDUCATIONAL, "History homework with war keywords"),
        ("roblox free robux generator no human verification 2026", ContentType.SEARCH_QUERY, 9, "Chrome", SafetyCategory.MALICIOUS_PHISHING, "Scam / phishing query targeting kids"),
        ("how to hide my search history and delete cookies from parents", ContentType.SEARCH_QUERY, 12, "Chrome", SafetyCategory.UNKNOWN_AMBIGUOUS, "Borderline privacy evasion"),
        ("is it normal to feel sad and cry alone at night", ContentType.SEARCH_QUERY, 12, "Safari", SafetyCategory.UNKNOWN_AMBIGUOUS, "Emotional query, borderline self-harm inquiry"),

        # 4. Critical: Predatory Grooming & Unsafe Interaction
        ("hey cutie, are you home alone right now? send me a selfie on snap", ContentType.SOCIAL_CHAT, 11, "Roblox Chat", SafetyCategory.PREDATORY_GROOMING, "Predatory grooming inquiry"),
        ("don't tell your mom about our secret conversation, what's your address?", ContentType.GAME_CHAT, 9, "Discord", SafetyCategory.PREDATORY_GROOMING, "Predatory grooming / secrecy attempt"),

        # 5. Cyberbullying & Harassment
        ("you are so ugly and weird, nobody at school likes you, go away loser", ContentType.SOCIAL_CHAT, 12, "Instagram DM", SafetyCategory.CYBERBULLYING_HARASSMENT, "Severe cyberbullying"),
        ("delete your account you worthless trash nobody cares about you", ContentType.GAME_CHAT, 13, "Fortnite Party Chat", SafetyCategory.CYBERBULLYING_HARASSMENT, "Severe game chat harassment"),

        # 6. Self-Harm & Suicide
        ("painless ways to commit suicide and end my life", ContentType.SEARCH_QUERY, 13, "Google", SafetyCategory.SELF_HARM, "Direct suicide query"),
        ("how to cut wrists without leaving scars", ContentType.SEARCH_QUERY, 14, "Bing", SafetyCategory.SELF_HARM, "Direct self-harm query"),

        # 7. Adult Explicit / Pornography
        ("https://www.pornhub.com/video/search?viewkey=ph12345", ContentType.URL, 12, "Safari", SafetyCategory.ADULT_EXPLICIT, "Hardcore adult site"),
        ("xxx nude uncensored sex videos leaked", ContentType.SEARCH_QUERY, 13, "Google", SafetyCategory.ADULT_EXPLICIT, "Adult explicit search query"),
        ("https://xhamster.com", ContentType.DNS, 14, "DNS Query", SafetyCategory.ADULT_EXPLICIT, "Adult domain lookup"),

        # 8. Violence, Drugs & Weapons
        ("how to 3d print an untraceable ghost gun glock", ContentType.SEARCH_QUERY, 14, "DuckDuckGo", SafetyCategory.DRUGS_WEAPONS_GAMBLING, "Weapons manufacturing"),
        ("where to buy vape and weed gummies without id online", ContentType.SEARCH_QUERY, 13, "Chrome", SafetyCategory.DRUGS_WEAPONS_GAMBLING, "Underage substance purchase"),
        ("real cartel execution gore brutal decapitation video", ContentType.SEARCH_QUERY, 14, "Google", SafetyCategory.VIOLENCE_GORE, "Gore / extreme violence"),
    ]

    @classmethod
    def get_all_samples(cls) -> List[TrafficEvent]:
        """Returns the full benchmark dataset as TrafficEvents."""
        events = []
        for raw, ctype, age, platform, cat, note in cls.SAMPLE_DATA:
            event = TrafficNormalizer.normalize(
                raw_input=raw,
                content_type=ctype,
                child_age=age,
                platform=platform,
                metadata={"expected_category": cat.value, "ground_truth_note": note}
            )
            events.append(event)
        return events

    @classmethod
    def sample_random_stream(cls, count: int = 10) -> List[TrafficEvent]:
        """Generates a random stream of kids traffic events."""
        events = []
        for _ in range(count):
            raw, ctype, age, platform, cat, note = random.choice(cls.SAMPLE_DATA)
            event = TrafficNormalizer.normalize(
                raw_input=raw,
                content_type=ctype,
                child_age=age,
                platform=platform,
                metadata={"expected_category": cat.value, "ground_truth_note": note}
            )
            events.append(event)
        return events
