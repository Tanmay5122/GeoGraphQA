from __future__ import annotations

import hashlib
import re
import unicodedata


def create_node_id(name: str, node_type: str) -> str:
    normalized = unicodedata.normalize("NFKC", name)
    normalized = normalized.casefold().strip()

    # \w is Unicode-aware in Python 3
    slug = re.sub(
        r"[^\w]+",
        "_",
        normalized,
        flags=re.UNICODE,
    ).strip("_")

    # Absolute guarantee: ID can never be empty
    if not slug:
        slug = hashlib.sha256(
            normalized.encode("utf-8")
        ).hexdigest()[:12]

    return f"{node_type.lower()}:{slug}"