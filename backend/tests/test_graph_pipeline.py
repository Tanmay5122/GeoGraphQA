from backend.pipeline.geograph_pipeline import GeoGraphPipeline

SAMPLE_TEXT = '''
India borders Pakistan.
India is a member of BRICS.
New Delhi is the capital of India.
Hindi is an official language of India.
'''

def main():
    pipeline = GeoGraphPipeline()

    result = pipeline.process_article(
        page_id=1,
        title="India_Test",
        url="https://example.com/india",
        summary="Integration test",
        text=SAMPLE_TEXT,
        persist=True,
    )

    graph = result.graph

    print("=" * 60)
    print("GRAPH PIPELINE TEST")
    print("=" * 60)
    print(f"Article       : {result.article.title}")
    print(f"Nodes         : {len(graph.nodes)}")
    print(f"Relationships : {len(graph.relationships)}")

    print("\nNodes")
    print("-" * 60)
    for node in graph.nodes:
        print(f"{node.node_type:15} {node.name} ({node.node_id})")

    print("\nRelationships")
    print("-" * 60)
    for rel in graph.relationships:
        print(f"{rel.source_id} --{rel.relation_type}--> {rel.target_id}")

    loaded = pipeline.load_graph("India_Test")
    print("\nPersistence Check")
    print("-" * 60)
    print(f"Loaded Nodes         : {len(loaded.nodes)}")
    print(f"Loaded Relationships : {len(loaded.relationships)}")

    assert len(graph.nodes) == len(loaded.nodes)
    assert len(graph.relationships) == len(loaded.relationships)

    print("\nSUCCESS: End-to-end pipeline executed successfully.")

if __name__ == "__main__":
    main()