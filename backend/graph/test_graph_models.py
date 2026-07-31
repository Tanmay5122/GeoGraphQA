from backend.graph.graph_models import (
    GraphDocument,
    GraphNode,
    GraphRelationship,
)


india = GraphNode(
    node_id="india",
    name="India",
    node_type="COUNTRY",
)

china = GraphNode(
    node_id="china",
    name="China",
    node_type="COUNTRY",
)

relationship = GraphRelationship(
    source_id="india",
    target_id="china",
    relation_type="BORDERS",
)

document = GraphDocument(
    source_title="India",
)

document.add_node(india)
document.add_node(china)

document.add_relationship(relationship)

print(document.to_dict())