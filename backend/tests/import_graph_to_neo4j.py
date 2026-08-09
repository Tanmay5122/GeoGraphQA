from __future__ import annotations

from backend.graph.graph_store import GraphStore
from backend.graph.neo4j_client import Neo4jClient


def main() -> None:

    print("=" * 60)
    print("IMPORT GRAPH INTO NEO4J")
    print("=" * 60)

    # --------------------------------------------------
    # JSON GRAPH STORE
    # --------------------------------------------------

    store = GraphStore(
        "datasets/graph"
    )

    # --------------------------------------------------
    # NEO4J
    # --------------------------------------------------

    client = Neo4jClient()

    try:

        # --------------------------------------------------
        # TEST CONNECTION
        # --------------------------------------------------

        print("\nChecking Neo4j connection...")

        if not client.verify_connection():

            print(
                "\nERROR: Could not connect to Neo4j."
            )

            return

        print(
            "Neo4j connection: SUCCESS"
        )

        # --------------------------------------------------
        # FIND GRAPH FILES
        # --------------------------------------------------

        documents = store.list_documents()

        if not documents:

            print(
                "\nNo graph documents found in:"
            )

            print(
                "datasets/graph"
            )

            return

        print(
            f"\nFound {len(documents)} graph(s):"
        )

        for name in documents:

            print(
                f"  - {name}"
            )

        # --------------------------------------------------
        # IMPORT EACH GRAPH
        # --------------------------------------------------

        for name in documents:

            print(
                "\n" + "-" * 60
            )

            print(
                f"Importing: {name}"
            )

            document = store.load(
                name
            )

            print(
                f"Nodes: "
                f"{len(document.nodes)}"
            )

            print(
                f"Relationships: "
                f"{len(document.relationships)}"
            )

            client.save_graph(
                document
            )

            print(
                "Import: SUCCESS"
            )

        # --------------------------------------------------
        # VERIFY
        # --------------------------------------------------

        print(
            "\n" + "=" * 60
        )

        print(
            "VERIFYING NEO4J GRAPH"
        )

        print(
            "=" * 60
        )

        nodes = client.get_nodes()

        relationships = (
            client.get_relationships()
        )

        print(
            f"\nNeo4j Nodes: "
            f"{len(nodes)}"
        )

        print(
            f"Neo4j Relationships: "
            f"{len(relationships)}"
        )

        # --------------------------------------------------
        # DISPLAY NODES
        # --------------------------------------------------

        print(
            "\nNodes:"
        )

        for node in nodes:

            print(
                f"  - "
                f"{node.get('name', 'Unknown')}"
                f" "
                f"({node.get('node_type', 'ENTITY')})"
            )

        # --------------------------------------------------
        # DISPLAY RELATIONSHIPS
        # --------------------------------------------------

        print(
            "\nRelationships:"
        )

        for relationship in relationships:

            print(
                f"  - "
                f"{relationship['source']}"
                f" "
                f"--[{relationship['relation']}]--> "
                f"{relationship['target']}"
            )

        print(
            "\n" + "=" * 60
        )

        print(
            "NEO4J IMPORT COMPLETE"
        )

        print(
            "=" * 60
        )

    finally:

        client.close()


if __name__ == "__main__":
    main()