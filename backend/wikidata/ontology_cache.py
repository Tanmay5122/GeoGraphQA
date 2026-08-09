from __future__ import annotations

"""
Persistent Ontology Cache.

Stores resolved ontology information for Wikidata entities.

Example:
Q668 -> ["COUNTRY"]
Q5   -> ["PERSON"]
"""

import json
from pathlib import Path


class OntologyCache:
    def __init__(
        self,
        cache_file: str | Path = "datasets/wikidata/ontology/ontology_cache.json",
    ) -> None:
        self.cache_file = Path(cache_file)
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)

        if self.cache_file.exists():
            try:
                self._cache: dict[str, list[str]] = json.loads(
                    self.cache_file.read_text(encoding="utf-8")
                )
            except Exception:
                self._cache = {}
        else:
            self._cache = {}

    def get(self, wikidata_id: str) -> set[str] | None:
        values = self._cache.get(wikidata_id)
        if values is None:
            return None
        return set(values)

    def put(
        self,
        wikidata_id: str,
        graph_types: set[str],
    ) -> None:
        self._cache[wikidata_id] = sorted(graph_types)
        self.save()

    def exists(
        self,
        wikidata_id: str,
    ) -> bool:
        return wikidata_id in self._cache

    def remove(
        self,
        wikidata_id: str,
    ) -> bool:
        if wikidata_id not in self._cache:
            return False

        del self._cache[wikidata_id]
        self.save()
        return True

    def clear(self) -> None:
        self._cache.clear()
        self.save()

    def save(self) -> None:
        tmp = self.cache_file.with_suffix(".tmp")

        tmp.write_text(
            json.dumps(
                self._cache,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        tmp.replace(self.cache_file)

    def items(self):
        return self._cache.items()

    def stats(self) -> dict[str, int]:
        return {
            "entries": len(self._cache),
            "storage_bytes": (
                self.cache_file.stat().st_size
                if self.cache_file.exists()
                else 0
            ),
        }

    def __contains__(
        self,
        wikidata_id: str,
    ) -> bool:
        return self.exists(wikidata_id)

    def __len__(self) -> int:
        return len(self._cache)