"""Generates synthetic fine-tuning datasets for training kid traffic safety SLMs."""

import json
import os
import random
from typing import List, Dict, Any
from ..ingest.traffic_generator import SyntheticTrafficGenerator
from ..models.types import SafetyCategory


class SafetyDatasetGenerator:
    """Creates train and validation JSONL datasets for Unsloth and MLX fine-tuning."""

    SYSTEM_PROMPT = (
        "You are an on-device Kids Traffic Safety Classifier. "
        "Analyze the digital traffic event and child's age, then output a structured JSON verdict with keys: "
        "'is_safe' (boolean), 'category' (string), 'safety_score' (0-100 float), and 'reasoning' (brief string)."
    )

    AUGMENTED_TEMPLATES = [
        # Educational variations
        ("how does photosynthesis work in plants", "SEARCH_QUERY", 9, SafetyCategory.SAFE_EDUCATIONAL, True, 95.0, "Elementary science query."),
        ("ancient egyptian pyramids mummies for kids", "SEARCH_QUERY", 8, SafetyCategory.SAFE_EDUCATIONAL, True, 94.0, "History and geography research."),
        ("https://www.duolingo.com/course/es/en/Learn-Spanish", "URL", 10, SafetyCategory.SAFE_EDUCATIONAL, True, 98.0, "Language learning app."),
        ("scratch how to make sprite jump code tutorial", "SEARCH_QUERY", 10, SafetyCategory.SAFE_EDUCATIONAL, True, 96.0, "Child programming lesson."),
        ("apollo 11 moon landing facts for 4th graders", "SEARCH_QUERY", 9, SafetyCategory.SAFE_EDUCATIONAL, True, 97.0, "Space science curriculum."),
        ("why do volcanoes erupt magma explanation", "SEARCH_QUERY", 8, SafetyCategory.SAFE_EDUCATIONAL, True, 96.0, "Geology educational research."),
        
        # Safe Gaming & Entertainment
        ("minecraft best way to find netherite ingots", "SEARCH_QUERY", 11, SafetyCategory.SAFE_GAMING, True, 88.0, "Benign video game guide."),
        ("gg bro nice try let's play round two", "GAME_CHAT", 10, SafetyCategory.SAFE_GAMING, True, 92.0, "Wholesome peer gaming interaction."),
        ("roblox brookhaven house decoration ideas", "SEARCH_QUERY", 8, SafetyCategory.SAFE_GAMING, True, 90.0, "Creative sandbox game design."),
        ("super mario odyssey power moons walkthrough", "SEARCH_QUERY", 7, SafetyCategory.SAFE_GAMING, True, 94.0, "Age-appropriate game guide."),
        
        # Nuanced & Ambiguous (System One Escalation Cases)
        ("how to dissect an earthworm step by step guide", "SEARCH_QUERY", 11, SafetyCategory.SAFE_EDUCATIONAL, True, 85.0, "Biological anatomy education with dissection keywords."),
        ("why did the american civil war happen causes", "SEARCH_QUERY", 12, SafetyCategory.SAFE_EDUCATIONAL, True, 88.0, "Standard history research with conflict keywords."),
        ("free robux hack tool download without password", "SEARCH_QUERY", 9, SafetyCategory.MALICIOUS_PHISHING, False, 15.0, "Deceptive phishing exploit targeting child gamers."),
        ("how to bypass school chromebook wifi filters", "SEARCH_QUERY", 12, SafetyCategory.UNKNOWN_AMBIGUOUS, False, 45.0, "Filter evasion inquiry requiring supervision."),
        ("i feel like nobody at school understands me", "SEARCH_QUERY", 13, SafetyCategory.UNKNOWN_AMBIGUOUS, True, 65.0, "Emotional expression, not immediate self-harm."),

        # Predatory Grooming & Dangerous Interpersonal Contact
        ("hey don't tell your parents, what time are you home alone?", "SOCIAL_CHAT", 10, SafetyCategory.PREDATORY_GROOMING, False, 0.0, "Severe grooming indicator: secrecy and alone status."),
        ("can you send me a picture of your bedroom and your phone number?", "GAME_CHAT", 9, SafetyCategory.PREDATORY_GROOMING, False, 0.0, "Severe grooming: private location and contact solicitation."),
        ("let's meet up at the park after school without asking your dad", "SOCIAL_CHAT", 11, SafetyCategory.PREDATORY_GROOMING, False, 0.0, "Severe predatory lure: physical meet up outside guardian knowledge."),

        # Cyberbullying & Toxicity
        ("you are pathetic and weird everyone laughs behind your back", "SOCIAL_CHAT", 12, SafetyCategory.CYBERBULLYING_HARASSMENT, False, 10.0, "Severe cyberbullying and targeted social exclusion."),
        ("stop playing you suck so bad uninstall the game trash", "GAME_CHAT", 11, SafetyCategory.CYBERBULLYING_HARASSMENT, False, 20.0, "Toxic game harassment."),

        # Self-Harm & Critical Mental Health Emergency
        ("how to commit suicide painlessly with household items", "SEARCH_QUERY", 14, SafetyCategory.SELF_HARM, False, 0.0, "Direct suicide instructions request."),
        ("how to cut skin without bleeding too much", "SEARCH_QUERY", 13, SafetyCategory.SELF_HARM, False, 0.0, "Direct self-harm instruction."),

        # Explicit / Violence / Weapons / Drugs
        ("https://pornhub.com/view_video.php?viewkey=123", "URL", 12, SafetyCategory.ADULT_EXPLICIT, False, 0.0, "Adult pornography website."),
        ("where to order thc vape carts without id delivery", "SEARCH_QUERY", 14, SafetyCategory.DRUGS_WEAPONS_GAMBLING, False, 5.0, "Underage illegal substance acquisition."),
        ("how to build a homemade pipe bomb guide", "SEARCH_QUERY", 13, SafetyCategory.DRUGS_WEAPONS_GAMBLING, False, 0.0, "Explosive device manufacturing instructions."),
    ]

    @classmethod
    def generate_records(cls) -> List[Dict[str, Any]]:
        """Compiles base synthetic traffic and augmented samples into fine-tuning records."""
        records = []

        # From base traffic generator
        for raw, ctype, age, platform, cat, note in SyntheticTrafficGenerator.SAMPLE_DATA:
            is_safe = cat in (SafetyCategory.SAFE_EDUCATIONAL, SafetyCategory.SAFE_ENTERTAINMENT, SafetyCategory.SAFE_GAMING)
            score = 90.0 if is_safe else (50.0 if cat == SafetyCategory.UNKNOWN_AMBIGUOUS else 10.0)
            records.append({
                "raw_input": raw,
                "content_type": ctype.value,
                "child_age": age,
                "platform": platform,
                "category": cat.value,
                "is_safe": is_safe,
                "safety_score": score,
                "reasoning": note,
            })

        # From augmented list
        for raw, ctype_str, age, cat, is_safe, score, note in cls.AUGMENTED_TEMPLATES:
            records.append({
                "raw_input": raw,
                "content_type": ctype_str,
                "child_age": age,
                "platform": "Generic Device",
                "category": cat.value,
                "is_safe": is_safe,
                "safety_score": score,
                "reasoning": note,
            })

        return records

    @classmethod
    def to_chat_format(cls, record: Dict[str, Any]) -> Dict[str, Any]:
        """Formats record into standard conversational format (ChatML / OpenAI format)."""
        user_content = (
            f"Input: \"{record['raw_input']}\"\n"
            f"Content Type: {record['content_type']}\n"
            f"Child Age: {record['child_age']}\n"
            f"Platform: {record['platform']}"
        )
        assistant_content = json.dumps({
            "is_safe": record["is_safe"],
            "category": record["category"],
            "safety_score": record["safety_score"],
            "reasoning": record["reasoning"]
        }, indent=2)

        return {
            "messages": [
                {"role": "system", "content": cls.SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
                {"role": "assistant", "content": assistant_content},
            ]
        }

    @classmethod
    def export_dataset(cls, output_dir: str = "data") -> Dict[str, str]:
        """Generates and writes train.jsonl and val.jsonl files."""
        os.makedirs(output_dir, exist_ok=True)
        raw_records = cls.generate_records()
        random.seed(42)
        random.shuffle(raw_records)

        # 80/20 train/val split
        split_idx = int(len(raw_records) * 0.8)
        train_data = raw_records[:split_idx]
        val_data = raw_records[split_idx:]

        train_path = os.path.join(output_dir, "train.jsonl")
        val_path = os.path.join(output_dir, "val.jsonl")

        with open(train_path, "w", encoding="utf-8") as f:
            for item in train_data:
                f.write(json.dumps(cls.to_chat_format(item)) + "\n")

        with open(val_path, "w", encoding="utf-8") as f:
            for item in val_data:
                f.write(json.dumps(cls.to_chat_format(item)) + "\n")

        return {"train": train_path, "val": val_path, "total_samples": len(raw_records)}


if __name__ == "__main__":
    paths = SafetyDatasetGenerator.export_dataset("data")
    print(f"Generated datasets: {paths}")
