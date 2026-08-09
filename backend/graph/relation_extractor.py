from __future__ import annotations

"""
GeoGraphQA Relation Extractor

Rule-based relation extraction from resolved entities.
This module creates graph edges only. Entity resolution is assumed complete.
"""

from dataclasses import dataclass
import logging
import re

from backend.graph.entity_resolution_models import ResolvedEntity
from backend.graph.graph_models import GraphRelationship

logger = logging.getLogger(__name__)


@dataclass(slots=True, frozen=True)
class RelationRule:
    pattern: str
    relation_type: str


class RelationExtractor:

    DEFAULT_RULES = (
        RelationRule(r"\bborder(?:s|ing)?\b", "BORDERS"),
        RelationRule(r"\bmember of\b", "MEMBER_OF"),
        RelationRule(r"\blocated in\b", "LOCATED_IN"),
        RelationRule(r"\bcapital of\b", "CAPITAL_OF"),
        RelationRule(r"\bofficial language\b", "OFFICIAL_LANGUAGE"),
        RelationRule(r"\breligion\b", "HAS_RELIGION"),
    )

    def __init__(
        self,
        rules: tuple[RelationRule, ...] | None = None,
    ) -> None:
        self._rules = rules or self.DEFAULT_RULES

    def extract(
        self,
        *,
        text: str,
        entities: list[ResolvedEntity],
    ) -> list[GraphRelationship]:

        relationships: list[GraphRelationship] = []

        resolved = [
            e for e in entities
            if e.resolved and (e.wikidata_id or e.entity_id)
        ]

        for i, source in enumerate(resolved):
            for target in resolved[i + 1:]:

                relation = self._detect_relation(
                    text=text,
                    source=source,
                    target=target,
                )

                if relation is None:
                    continue

                relationships.append(
                    GraphRelationship(
                        source_id=source.wikidata_id or source.entity_id,
                        target_id=target.wikidata_id or target.entity_id,
                        relation_type=relation,
                        properties={
                            "confidence": 0.70,
                            "extractor": "rule_based_v1",
                        },
                    )
                )

        logger.info(
            "Extracted %d relationship(s)",
            len(relationships),
        )

        return relationships

    def _detect_relation(
        self,
        *,
        text: str,
        source: ResolvedEntity,
        target: ResolvedEntity,
    ) -> str | None:

        lower = text.casefold()

        if source.canonical_name.casefold() not in lower:
            return None

        if target.canonical_name.casefold() not in lower:
            return None

        start = min(
            lower.find(source.canonical_name.casefold()),
            lower.find(target.canonical_name.casefold()),
        )
        end = max(
            lower.find(source.canonical_name.casefold()),
            lower.find(target.canonical_name.casefold()),
        )

        window = lower[start:end + 200]

        for rule in self._rules:
            if re.search(rule.pattern, window):
                return rule.relation_type

        return None