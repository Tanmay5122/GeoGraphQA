from backend.wikidata.wikidata_client import WikidataClient
from backend.wikidata.wikidata_ontology import WikidataOntologyResolver


TEST_ENTITIES = {
    "India": "Q668",
    "Indus River": "Q7348",
    "East India Company": "Q83164",
    "Mughal Empire": "Q33296",
    "Vijayanagara Empire": "Q167639",
}


with WikidataClient() as client:

    resolver = WikidataOntologyResolver(
        client=client,
        max_depth=3,
    )

    for name, qid in TEST_ENTITIES.items():

        types = resolver.resolve_types(
            qid
        )

        print("=" * 60)
        print("Entity     :", name)
        print("Wikidata   :", qid)
        print("Graph Types:", sorted(types))