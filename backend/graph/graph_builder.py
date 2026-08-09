from __future__ import annotations

"""
GeoGraphQA Graph Builder

Builds a GraphDocument from resolved entities.

Responsibilities
----------------
- Filter unresolved entities
- Remove duplicate nodes
- Preserve provenance (source article)
- Create GraphDocument
- Do NOT create relationships (handled later)
"""

from dataclasses import dataclass
import logging

from backend.graph.graph_models import (
    GraphDocument,
    GraphNode,
)
from backend.graph.entity_resolution_models import (
    ResolvedEntity,
)

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class GraphBuilderConfig:
    include_unresolved: bool = False
    minimum_confidence: float = 0.0


class GraphBuilder:

    def __init__(
        self,
        config: GraphBuilderConfig | None = None,
    ) -> None:

        self.config = config or GraphBuilderConfig()

    def build(
        self,
        *,
        source_title: str,
        entities: list[ResolvedEntity],
    ) -> GraphDocument:
        """
        Build a GraphDocument from resolved entities.
        """

        document = GraphDocument(
            source_title=source_title
        )

        seen: set[str] = set()

        for entity in entities:

            if (
                not self.config.include_unresolved
                and not entity.resolved
            ):
                continue

            if (
                entity.confidence
                < self.config.minimum_confidence
            ):
                continue

            if entity.entity_id in seen:
                continue

            seen.add(entity.entity_id)

            node = GraphNode(
                node_id=entity.entity_id,
                name=entity.canonical_name,
                node_type=entity.entity_type,
                properties={
                    "original_name": entity.original_name,
                    "wikidata_id": entity.wikidata_id,
                    "description": entity.description,
                    "aliases": entity.aliases,
                    "confidence": entity.confidence,
                    "resolved": entity.resolved,
                    "source": source_title,
                },
            )

            document.add_node(node)

        logger.info(
            "Built graph '%s' with %d node(s)",
            source_title,
            len(document.nodes),
        )

        return document

    def merge(
        self,
        documents: list[GraphDocument],
    ) -> GraphDocument:
        """
        Merge multiple GraphDocuments into one.
        Relationships are preserved.
        """

        merged = GraphDocument(
            source_title="merged"
        )

        node_ids: set[str] = set()

        for doc in documents:

            for node in doc.nodes:

                if node.node_id in node_ids:
                    continue

                node_ids.add(node.node_id)
                merged.add_node(node)

            for relationship in doc.relationships:
                merged.add_relationship(
                    relationship
                )

        logger.info(
            "Merged %d graph document(s) into %d node(s)",
            len(documents),
            len(merged.nodes),
        )

        return merged

    @staticmethod
    def statistics(
        document: GraphDocument,
    ) -> dict[str, int]:
        """
        Basic graph statistics.
        """

        return {
            "nodes": len(document.nodes),
            "relationships": len(document.relationships),
        }