"""Normalizes and extracts features from raw kids traffic (DNS, HTTP/S, Chat, Search)."""

from urllib.parse import urlparse, parse_qs, unquote
import re
from typing import Optional, Dict
from ..models.types import ContentType, TrafficEvent, age_to_group


class TrafficNormalizer:
    """Parses raw intercepted network packets, DNS requests, or application events."""

    SEARCH_ENGINES = {
        "google.com": "q",
        "bing.com": "q",
        "duckduckgo.com": "q",
        "youtube.com": "search_query",
        "kiddle.co": "q",
        "yahoo.com": "p",
    }

    @classmethod
    def normalize(
        cls,
        raw_input: str,
        content_type: Optional[ContentType] = None,
        child_age: int = 9,
        platform: str = "Browser",
        metadata: Optional[Dict] = None,
    ) -> TrafficEvent:
        raw_str = raw_input.strip()
        metadata = metadata or {}

        # Autodetect content type if not explicitly provided
        if content_type is None:
            if raw_str.startswith(("http://", "https://", "www.")):
                content_type = ContentType.URL
            elif " " in raw_str and len(raw_str.split()) > 2 and any(raw_str.endswith(p) for p in [".", "!", "?"]):
                content_type = ContentType.SOCIAL_CHAT
            elif "." in raw_str and not " " in raw_str:
                content_type = ContentType.DNS
            else:
                content_type = ContentType.SEARCH_QUERY

        domain = None
        query_terms = None
        text_snippet = None

        if content_type in (ContentType.URL, ContentType.VIDEO_STREAM):
            if not raw_str.startswith(("http://", "https://")):
                url_to_parse = "https://" + raw_str
            else:
                url_to_parse = raw_str

            parsed = urlparse(url_to_parse)
            domain = parsed.netloc.lower()
            if domain.startswith("www."):
                domain = domain[4:]

            # Extract search query if it's a search engine or video platform
            for search_host, param in cls.SEARCH_ENGINES.items():
                if search_host in domain:
                    params = parse_qs(parsed.query)
                    if param in params:
                        query_terms = unquote(params[param][0])
                        break

            # Path & snippet
            path_clean = unquote(parsed.path).replace("/", " ").strip()
            text_snippet = f"Domain: {domain}. Path: {path_clean}"
            if query_terms:
                text_snippet += f". Search: {query_terms}"

        elif content_type == ContentType.DNS:
            domain = raw_str.lower()
            if domain.startswith("www."):
                domain = domain[4:]
            text_snippet = f"DNS lookup for host {domain}"

        elif content_type == ContentType.SEARCH_QUERY:
            query_terms = raw_str
            text_snippet = f"Search query: {raw_str}"

        elif content_type in (ContentType.SOCIAL_CHAT, ContentType.GAME_CHAT):
            text_snippet = raw_str

        return TrafficEvent(
            content_type=content_type,
            raw_input=raw_str,
            domain=domain,
            query_terms=query_terms,
            text_snippet=text_snippet,
            child_age=child_age,
            age_group=age_to_group(child_age),
            platform=platform,
            metadata=metadata,
        )
