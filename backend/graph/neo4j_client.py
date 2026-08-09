from __future__ import annotations

import os
from typing import Any

from neo4j import GraphDatabase

from backend.graph.graph_models import GraphDocument


class Neo4jClient:

    def __init__(
        self,
        uri: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> None:

        self.uri = uri or os.getenv(
            "NEO4J_URI",
            "bolt://localhost:7687",
        )

        self.username = username or os.getenv(
            "NEO4J_USERNAME",
            "neo4j",
        )

        self.password = password or os.getenv(
            "NEO4J_PASSWORD",
            "password",
        )

        self.driver = GraphDatabase.driver(
            self.uri,
            auth=(
                self.username,
                self.password,
            ),
        )

    # ======================================================
    # CONNECTION TEST
    # ======================================================

    def verify_connection(self) -> bool:

        try:

            with self.driver.session() as session:

                result = session.run(
                    "RETURN 1 AS value"
                )

                record = result.single()

                return (
                    record is not None
                    and record["value"] == 1
                )

        except Exception as exc:

            print(
                f"Neo4j connection failed: {exc}"
            )

            return False

    # ======================================================
    # CLEAR DATABASE
    # ======================================================

    def clear(self) -> None:

        with self.driver.session() as session:

            session.run(
                "MATCH (n) DETACH DELETE n"
            )

    # ======================================================
    # SAVE GRAPH
    # ======================================================

    def save_graph(
        self,
        document: GraphDocument,
    ) -> None:

        with self.driver.session() as session:

            # --------------------------------------------------
            # Nodes
            # --------------------------------------------------

            for node in document.nodes:

                properties = dict(
                    node.properties
                )

                properties["node_id"] = (
                    node.node_id
                )

                properties["name"] = (
                    node.name
                )

                properties["node_type"] = (
                    node.node_type
                )

                session.run(
                    """
                    MERGE (n:Entity {
                        node_id: $node_id
                    })

                    SET
                        n.name = $name,
                        n.node_type = $node_type

                    SET n += $properties
                    """,
                    node_id=node.node_id,
                    name=node.name,
                    node_type=node.node_type,
                    properties=properties,
                )

            # --------------------------------------------------
            # Relationships
            # --------------------------------------------------

            for relationship in (
                document.relationships
            ):

                session.run(
                    """
                    MATCH (
                        a:Entity {
                            node_id: $source_id
                        }
                    )

                    MATCH (
                        b:Entity {
                            node_id: $target_id
                        }
                    )

                    MERGE (
                        a
                    )-[r:RELATION {
                        relation_type: $relation_type
                    }]->(
                        b
                    )

                    SET r += $properties
                    """,
                    source_id=relationship.source_id,
                    target_id=relationship.target_id,
                    relation_type=(
                        relationship.relation_type
                    ),
                    properties=(
                        relationship.properties
                    ),
                )

    # ======================================================
    # GET NODES
    # ======================================================

    def get_nodes(
        self,
    ) -> list[dict[str, Any]]:

        with self.driver.session() as session:

            result = session.run(
                """
                MATCH (n:Entity)

                RETURN n

                ORDER BY n.name
                """
            )

            return [
                dict(record["n"])
                for record in result
            ]

    # ======================================================
    # GET RELATIONSHIPS
    # ======================================================

    def get_relationships(
        self,
    ) -> list[dict[str, Any]]:

        with self.driver.session() as session:

            result = session.run(
                """
                MATCH (
                    a:Entity
                )-[r:RELATION]->(
                    b:Entity
                )

                RETURN
                    a.name AS source,
                    a.node_id AS source_id,
                    r.relation_type AS relation,
                    b.name AS target,
                    b.node_id AS target_id

                ORDER BY source
                """
            )

            return [
                dict(record)
                for record in result
            ]

    # ======================================================
    # FIND ENTITY
    # ======================================================

    def find_entity(
        self,
        name: str,
    ) -> list[dict[str, Any]]:

        with self.driver.session() as session:

            result = session.run(
                """
                MATCH (n:Entity)

                WHERE toLower(n.name)
                      CONTAINS toLower($name)

                RETURN n

                ORDER BY n.name
                """,
                name=name,
            )

            return [
                dict(record["n"])
                for record in result
            ]

    # ======================================================
    # FIND RELATIONSHIPS
    # ======================================================

    def find_relationships(
        self,
        entity_name: str,
    ) -> list[dict[str, Any]]:

        with self.driver.session() as session:

            result = session.run(
                """
                MATCH (
                    a:Entity
                )-[r:RELATION]->(
                    b:Entity
                )

                WHERE
                    toLower(a.name)
                    CONTAINS toLower($name)

                    OR

                    toLower(b.name)
                    CONTAINS toLower($name)

                RETURN
                    a.name AS source,
                    r.relation_type AS relation,
                    b.name AS target

                ORDER BY source
                """,
                name=entity_name,
            )

            return [
                dict(record)
                for record in result
            ]

    # ======================================================
    # CLOSE
    # ======================================================

    def close(self) -> None:

        self.driver.close()


if __name__ == "__main__":

    client = Neo4jClient()

    try:

        if client.verify_connection():

            print(
                "Neo4j connection: SUCCESS"
            )

        else:

            print(
                "Neo4j connection: FAILED"
            )

    finally:

        client.close()