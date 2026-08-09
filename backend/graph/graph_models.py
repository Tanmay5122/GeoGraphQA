from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class GraphNode:
    """
    Represents a node in the GeoGraph knowledge graph.
    """

    node_id: str
    name: str
    node_type: str

    properties: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class GraphRelationship:
    """
    Represents a directed relationship between two graph nodes.
    """

    source_id: str
    target_id: str
    relation_type: str

    properties: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class GraphDocument:
    """
    Graph representation extracted from one source article.
    """

    source_title: str

    nodes: list[GraphNode] = field(default_factory=list)

    relationships: list[GraphRelationship] = field(
        default_factory=list
    )

    def add_node(self, node: GraphNode) -> None:
        if node not in self.nodes:
            self.nodes.append(node)

    def add_relationship(
        self,
        relationship: GraphRelationship,
    ) -> None:
        if relationship not in self.relationships:
            self.relationships.append(relationship)

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_title": self.source_title,
            "nodes": [
                node.to_dict()
                for node in self.nodes
            ],
            "relationships": [
                relationship.to_dict()
                for relationship in self.relationships
            ],
        }