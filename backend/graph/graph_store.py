from __future__ import annotations

"""
GeoGraphQA Graph Store

JSON persistence layer for GraphDocument.

Future implementations (Neo4j, Memgraph, etc.) should expose the
same public API.
"""

import json
import logging
from pathlib import Path

from backend.graph.graph_models import (
    GraphDocument,
    GraphNode,
    GraphRelationship,
)

logger = logging.getLogger(__name__)


class GraphStore:

    def __init__(
        self,
        store_dir: str | Path = "datasets/graph",
    ) -> None:

        self.store_dir = Path(store_dir)
        self.store_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def save(
        self,
        document: GraphDocument,
    ) -> Path:

        path = (
            self.store_dir
            / f"{document.source_title}.json"
        )

        with open(
            path,
            "w",
            encoding="utf-8",
        ) as fp:

            json.dump(
                document.to_dict(),
                fp,
                indent=2,
                ensure_ascii=False,
            )

        logger.info(
            "Saved graph %s",
            path,
        )

        return path

    def load(
        self,
        source_title: str,
    ) -> GraphDocument:

        path = (
            self.store_dir
            / f"{source_title}.json"
        )

        if not path.exists():
            raise FileNotFoundError(path)

        with open(
            path,
            "r",
            encoding="utf-8",
        ) as fp:

            data = json.load(fp)

        document = GraphDocument(
            source_title=data["source_title"]
        )

        for node in data.get("nodes", []):

            document.add_node(
                GraphNode(
                    node_id=node["node_id"],
                    name=node["name"],
                    node_type=node["node_type"],
                    properties=node.get(
                        "properties",
                        {},
                    ),
                )
            )

        for rel in data.get(
            "relationships",
            [],
        ):

            document.add_relationship(
                GraphRelationship(
                    source_id=rel["source_id"],
                    target_id=rel["target_id"],
                    relation_type=rel["relation_type"],
                    properties=rel.get(
                        "properties",
                        {},
                    ),
                )
            )

        logger.info(
            "Loaded graph %s",
            source_title,
        )

        return document

    def exists(
        self,
        source_title: str,
    ) -> bool:

        return (
            self.store_dir
            / f"{source_title}.json"
        ).exists()

    def delete(
        self,
        source_title: str,
    ) -> bool:

        path = (
            self.store_dir
            / f"{source_title}.json"
        )

        if not path.exists():
            return False

        path.unlink()

        logger.info(
            "Deleted graph %s",
            source_title,
        )

        return True

    def list_documents(
        self,
    ) -> list[str]:

        return sorted(
            p.stem
            for p in self.store_dir.glob(
                "*.json"
            )
        )

    def statistics(
        self,
    ) -> dict[str, int]:

        files = list(
            self.store_dir.glob("*.json")
        )

        return {
            "documents": len(files),
        }