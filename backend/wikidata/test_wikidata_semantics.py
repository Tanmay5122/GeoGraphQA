from backend.wikidata.wikidata_client import WikidataClient
from backend.wikidata.wikidata_type_mapper import WikidataTypeMapper


TEST_ENTITIES = {
    "India": "Q668",
    "Indus River": "Q7348",
    "East India Company": "Q83164",
    "Mughal Empire": "Q33296",
}


with WikidataClient() as client:

    for name, qid in TEST_ENTITIES.items():

        types = client.get_types(qid)

        mapped = WikidataTypeMapper.map_types(
            types["instance_of"],
            types["subclass_of"],
        )

        print("=" * 60)
        print("Entity      :", name)
        print("Wikidata    :", qid)
        print("Instance of :", types["instance_of"])
        print("Subclass of :", types["subclass_of"])
        print("GeoGraphQA  :", mapped)