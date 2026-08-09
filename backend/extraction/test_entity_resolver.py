from backend.data_collection.storage.article_storage import ArticleStorage
from backend.extraction.entity_extractor import EntityExtractor
from backend.extraction.entity_normalizer import EntityNormalizer
from backend.extraction.entity_resolver import EntityResolver


storage = ArticleStorage()

article = storage.load("India")

extractor = EntityExtractor()
normalizer = EntityNormalizer()
resolver = EntityResolver()

raw_entities = extractor.extract(article)
entities = normalizer.normalize(raw_entities)

test_names = {
    "India",
    "Pakistan",
    "China",
    "Maldives",
    "Indian Ocean",
    "Hinduism",
    "Sanskrit",
}

for entity in entities:

    if entity.name not in test_names:
        continue

    result = resolver.resolve(entity)

    print()
    print("Original :", result.original_name)
    print("Canonical:", result.canonical_name)
    print("Wikidata :", result.wikidata_id)
    print("Type     :", result.entity_type)
    print("Resolved :", result.resolved)
    print("Desc     :", result.description)

resolver.close()
