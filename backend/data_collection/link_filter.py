from __future__ import annotations

import re


class LinkFilter:

    INVALID_PREFIXES = (
        "Category:",
        "Wikipedia:",
        "Portal:",
        "Template:",
        "Help:",
        "Special:",
        "Talk:",
        "User:",
        "File:",
        "Draft:",
        "MediaWiki:",
        "TimedText:",
        "Module:",
    )

    INVALID_PATTERNS = (
        r"^List of ",
        r"^\d+$",
        r"^ISO ",
        r"^ISBN",
        r"^Template:",
        r"^Category:",
    )

    @classmethod
    def is_valid(cls, title: str) -> bool:

        if not title:
            return False

        title = title.strip()

        if any(title.startswith(prefix) for prefix in cls.INVALID_PREFIXES):
            return False

        for pattern in cls.INVALID_PATTERNS:
            if re.match(pattern, title):
                return False

        return True

    @classmethod
    def filter(cls, links: list[str]) -> list[str]:

        seen = set()
        filtered = []

        for link in links:

            if not cls.is_valid(link):
                continue

            if link in seen:
                continue

            seen.add(link)
            filtered.append(link)

        return filtered