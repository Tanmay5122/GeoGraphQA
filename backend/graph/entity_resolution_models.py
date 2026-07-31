from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ResolvedEntity:
    original_name: str
    canonical_name: str
    entity_type: str
    entity_id: str

    wikidata_id: str | None = None
    wikipedia_title: str | None = None

    description: str | None = None
    confidence: float = 0.0

    aliases: list[str] = field(default_factory=list)

    resolved: bool = False