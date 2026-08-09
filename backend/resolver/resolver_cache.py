from __future__ import annotations

"""
GeoGraphQA Resolver Cache

Lightweight in-memory cache for resolved entities and ranked candidates.
"""

from dataclasses import dataclass, field
from time import time

from backend.graph.entity_resolution_models import ResolvedEntity
from backend.resolver.candidate import RankedCandidate


@dataclass(slots=True)
class CacheEntry:
    value: object
    created_at: float = field(default_factory=time)


class ResolverCache:

    def __init__(
        self,
        ttl_seconds: int = 3600,
    ) -> None:
        self.ttl_seconds = ttl_seconds

        self._entity_cache: dict[str, CacheEntry] = {}
        self._ranking_cache: dict[str, CacheEntry] = {}

    def _expired(self, entry: CacheEntry) -> bool:
        return (time() - entry.created_at) > self.ttl_seconds

    # ---------- Entity Cache ----------

    def get_entity(
        self,
        key: str,
    ) -> ResolvedEntity | None:

        entry = self._entity_cache.get(key)

        if entry is None:
            return None

        if self._expired(entry):
            del self._entity_cache[key]
            return None

        return entry.value  # type: ignore

    def put_entity(
        self,
        key: str,
        entity: ResolvedEntity,
    ) -> None:
        self._entity_cache[key] = CacheEntry(entity)

    # ---------- Ranking Cache ----------

    def get_ranking(
        self,
        key: str,
    ) -> list[RankedCandidate] | None:

        entry = self._ranking_cache.get(key)

        if entry is None:
            return None

        if self._expired(entry):
            del self._ranking_cache[key]
            return None

        return entry.value  # type: ignore

    def put_ranking(
        self,
        key: str,
        ranking: list[RankedCandidate],
    ) -> None:
        self._ranking_cache[key] = CacheEntry(ranking)

    # ---------- Utilities ----------

    def clear(self) -> None:
        self._entity_cache.clear()
        self._ranking_cache.clear()

    def prune(self) -> None:
        for cache in (self._entity_cache, self._ranking_cache):
            expired = [
                k for k, v in cache.items()
                if self._expired(v)
            ]
            for key in expired:
                del cache[key]

    def stats(self) -> dict[str, int]:
        self.prune()
        return {
            "entity_entries": len(self._entity_cache),
            "ranking_entries": len(self._ranking_cache),
            "total_entries": (
                len(self._entity_cache)
                + len(self._ranking_cache)
            ),
        }

    def __len__(self) -> int:
        self.prune()
        return (
            len(self._entity_cache)
            + len(self._ranking_cache)
        )