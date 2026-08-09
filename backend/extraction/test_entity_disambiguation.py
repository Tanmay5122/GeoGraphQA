from backend.data_collection.storage.article_storage import ArticleStorage
from backend.extraction.entity_extractor import EntityExtractor
from backend.extraction.entity_normalizer import EntityNormalizer
from backend.extraction.entity_resolver import EntityResolver


TARGETS = {
    "Indus",
    "Kashmir",
    "Hindustan",
    "Bharat",
    "Mughal Empire",
    "Vijayanagara Empire",
    "East India Company",
}


storage = ArticleStorage()

article = storage.load("India")

extractor = EntityExtractor()

normalizer = EntityNormalizer()

resolver = EntityResolver()


raw_entities = extractor.extract(
    article
)

entities = normalizer.normalize(
    raw_entities
)


# Use article context during entity resolution.
#
# 5000 characters is enough for this experiment
# without passing the entire Wikipedia article.
context = article.text[:5000]


print()
print("=" * 70)
print("GeoGraphQA Entity Disambiguation Test")
print("=" * 70)


for entity in entities:

    if entity.name not in TARGETS:
        continue

    result = resolver.resolve(
        entity,
        context=context,
    )

    print("-" * 70)

    print(
        f"Original   : "
        f"{result.original_name}"
    )

    print(
        f"spaCy Type : "
        f"{entity.node_type}"
    )

    print(
        f"Canonical  : "
        f"{result.canonical_name}"
    )

    print(
        f"Wikidata   : "
        f"{result.wikidata_id}"
    )

    print(
        f"Description: "
        f"{result.description}"
    )

    print(
        f"Confidence : "
        f"{result.confidence:.3f}"
    )

    print(
        f"Resolved   : "
        f"{result.resolved}"
    )


print("-" * 70)

resolver.close()