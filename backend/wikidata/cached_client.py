from __future__ import annotations

"""
Cached Wikidata client.

Lookup order:
1. SearchCache
2. EntityCache
3. WikidataClient
"""

from typing import Any

from backend.wikidata.entity_cache import EntityCache
from backend.wikidata.search_cache import SearchCache
from backend.wikidata.wikidata_client import WikidataClient


class CachedWikidataClient:
    def __init__(
        self,
        client: WikidataClient | None = None,
        entity_cache: EntityCache | None = None,
        search_cache: SearchCache | None = None,
    ) -> None:
        self.client = client or WikidataClient()
        self.entity_cache = entity_cache or EntityCache()
        self.search_cache = search_cache or SearchCache()

    def search(self, name: str, limit: int = 5) -> list[dict[str, Any]]:
        cached_qid = self.search_cache.get(name)
        if cached_qid:
            entity = self.get_entity(cached_qid)
            if entity:
                return [{
                    "id": cached_qid,
                    "label": entity.get("labels", {}).get("en", {}).get("value", name),
                    "description": entity.get("descriptions", {}).get("en", {}).get("value", ""),
                }]

        results = self.client.search(name, limit)

        if results:
            qid = results[0].get("id")
            if qid:
                self.search_cache.put(name, qid)

        return results

    def get_entity(self, wikidata_id: str) -> dict[str, Any] | None:
        entity = self.entity_cache.get(wikidata_id)
        if entity is not None:
            return entity

        entity = self.client.get_entity(wikidata_id)
        if entity is not None:
            self.entity_cache.put(wikidata_id, entity)
        return entity

    def get_types(self, wikidata_id: str) -> dict[str, list[str]]:
        entity = self.get_entity(wikidata_id)
        if not entity:
            return {"instance_of": [], "subclass_of": []}

        claims = entity.get("claims", {})

        return {
            "instance_of": self.client._extract_item_ids(claims.get("P31", [])),
            "subclass_of": self.client._extract_item_ids(claims.get("P279", [])),
        }

    def clear_memory_cache(self) -> None:
        self.client.clear_memory_cache()

    def close(self) -> None:
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()