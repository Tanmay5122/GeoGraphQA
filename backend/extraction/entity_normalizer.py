from __future__ import annotations

from backend.models.graph_models import GraphNode
from backend.graph.id_utils import create_node_id


class EntityNormalizer:
    """
    Cleans, canonicalizes, filters, and deduplicates
    entities produced by the NER pipeline.
    """

    LEADING_ARTICLES = (
        "the ",
        "a ",
        "an ",
    )

    INVALID_NAMES = {
        "bce",
        "ce",
        "ad",
        "bc",
        "socio",
    }

    # Temporary overrides.
    # These will eventually be replaced by Wikidata-based typing.
    TYPE_OVERRIDES = {
        # Countries
        "india": "COUNTRY",
        "pakistan": "COUNTRY",
        "china": "COUNTRY",
        "nepal": "COUNTRY",
        "bhutan": "COUNTRY",
        "bangladesh": "COUNTRY",
        "myanmar": "COUNTRY",
        "sri lanka": "COUNTRY",
        "maldives": "COUNTRY",

        # Regions
        "south asia": "REGION",
        "south india": "REGION",
        "southeast asia": "REGION",
        "africa": "REGION",

        # Water bodies
        "indian ocean": "OCEAN",
        "arabian sea": "SEA",
        "bay of bengal": "SEA",

        # Religions
        "hinduism": "RELIGION",
        "judaism": "RELIGION",

        # Languages
        "sanskrit": "LANGUAGE",
    }

    CANONICAL_ALIASES = {
        "republic of india": "India",
        "the republic of india": "India",
    }

    def normalize(
        self,
        entities: list[GraphNode],
    ) -> list[GraphNode]:

        normalized: dict[str, GraphNode] = {}

        for entity in entities:

            name = self._clean_name(entity.name)

            if not self._is_valid(name):
                continue

            name = self.CANONICAL_ALIASES.get(
                name.casefold(),
                name,
            )

            node_type = self.TYPE_OVERRIDES.get(
                name.casefold(),
                entity.node_type,
            )

            node_id = create_node_id(
                name,
                node_type,
            )

            if node_id in normalized:
                continue

            normalized[node_id] = GraphNode(
                node_id=node_id,
                name=name,
                node_type=node_type,
                properties=entity.properties.copy(),
            )

        return list(normalized.values())

    @classmethod
    def _clean_name(
        cls,
        name: str,
    ) -> str:

        name = " ".join(name.split()).strip()

        lowered = name.casefold()

        for article in cls.LEADING_ARTICLES:
            if lowered.startswith(article):
                name = name[len(article):].strip()
                break

        return name

    @classmethod
    def _is_valid(
        cls,
        name: str,
    ) -> bool:

        if len(name) < 2:
            return False

        if name.casefold() in cls.INVALID_NAMES:
            return False

        if name.isdigit():
            return False

        if not any(character.isalpha() for character in name):
            return False

        return True