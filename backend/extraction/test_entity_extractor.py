from backend.data_collection.storage.article_storage import ArticleStorage
from backend.extraction.entity_extractor import EntityExtractor
from backend.extraction.entity_normalizer import EntityNormalizer


storage = ArticleStorage()

article = storage.load("India")

extractor = EntityExtractor()
normalizer = EntityNormalizer()

raw_entities = extractor.extract(article)
entities = normalizer.normalize(raw_entities)

print(f"\nRaw entities: {len(raw_entities)}")
print(f"Normalized entities: {len(entities)}\n")

for entity in entities[:40]:
    print(
        f"{entity.node_type:<15} "
        f"{entity.name:<40} "
        f"{entity.node_id}"
    )