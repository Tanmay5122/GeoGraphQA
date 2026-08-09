from __future__ import annotations

"""
Persistent search cache.

Caches entity search queries:

    "India" -> "Q668"

to avoid repeated Wikidata search requests.
"""

import json
from pathlib import Path


class SearchCache:
    def __init__(
        self,
        cache_file: str | Path = "datasets/wikidata/cache/search_cache.json",
    ) -> None:
        self.cache_file = Path(cache_file)
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)

        if self.cache_file.exists():
            try:
                self._cache = json.loads(self.cache_file.read_text(encoding="utf-8"))
            except Exception:
                self._cache = {}
        else:
            self._cache = {}

    @staticmethod
    def _key(query: str) -> str:
        return query.strip().casefold()

    def get(self, query: str) -> str | None:
        return self._cache.get(self._key(query))

    def put(self, query: str, wikidata_id: str) -> None:
        self._cache[self._key(query)] = wikidata_id
        self.save()

    def exists(self, query: str) -> bool:
        return self._key(query) in self._cache

    def remove(self, query: str) -> bool:
        key = self._key(query)
        if key not in self._cache:
            return False
        del self._cache[key]
        self.save()
        return True

    def clear(self) -> None:
        self._cache.clear()
        self.save()

    def save(self) -> None:
        tmp = self.cache_file.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(self._cache, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        tmp.replace(self.cache_file)

    def items(self):
        return self._cache.items()

    def stats(self) -> dict[str, int]:
        return {
            "entries": len(self._cache),
            "storage_bytes": self.cache_file.stat().st_size if self.cache_file.exists() else 0,
        }

    def __contains__(self, query: str) -> bool:
        return self.exists(query)

    def __len__(self) -> int:
        return len(self._cache)