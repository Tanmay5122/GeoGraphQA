from __future__ import annotations

"""
GeoGraphQA Cached Wikidata Ontology Resolver.

Uses:
- CachedWikidataClient
- OntologyCache

Only traverses Wikidata when a type is not already cached.
"""

from backend.wikidata.cached_client import CachedWikidataClient
from backend.wikidata.ontology_cache import OntologyCache
from backend.wikidata.wikidata_type_mapper import WikidataTypeMapper


class WikidataOntologyResolver:

    def __init__(
        self,
        client: CachedWikidataClient | None = None,
        ontology_cache: OntologyCache | None = None,
        max_depth: int = 2,
    ) -> None:

        self.client = client or CachedWikidataClient()
        self.cache = ontology_cache or OntologyCache()
        self.max_depth = max_depth

        self._parent_cache: dict[str, list[str]] = {}

    def resolve_types(
        self,
        wikidata_id: str,
    ) -> set[str]:

        cached = self.cache.get(wikidata_id)
        if cached is not None:
            return cached

        entity_types = self.client.get_types(wikidata_id)

        instance_of = entity_types.get("instance_of", [])
        subclass_of = entity_types.get("subclass_of", [])

        direct = WikidataTypeMapper.map_types(
            instance_of,
            subclass_of,
        )

        if direct:
            result = self._reduce_types(direct)
            self.cache.put(wikidata_id, result)
            return result

        resolved: set[str] = set()

        roots = list(dict.fromkeys(instance_of + subclass_of))

        for node in roots:
            resolved.update(
                self._walk(
                    node=node,
                    depth=0,
                    visited=set(),
                )
            )

        resolved = self._reduce_types(resolved)
        self.cache.put(wikidata_id, resolved)
        return resolved

    def _walk(
        self,
        *,
        node: str,
        depth: int,
        visited: set[str],
    ) -> set[str]:

        if depth > self.max_depth or node in visited:
            return set()

        mapped = WikidataTypeMapper.TYPE_MAP.get(node)
        if mapped:
            return {mapped}

        visited = visited | {node}

        resolved: set[str] = set()

        for parent in self._parents(node):
            resolved.update(
                self._walk(
                    node=parent,
                    depth=depth + 1,
                    visited=visited,
                )
            )

        return resolved

    def _parents(
        self,
        node: str,
    ) -> list[str]:

        cached = self._parent_cache.get(node)
        if cached is not None:
            return cached

        types = self.client.get_types(node)

        parents = (
            types.get("subclass_of", [])
            or types.get("instance_of", [])
        )

        parents = list(dict.fromkeys(parents))

        self._parent_cache[node] = parents

        return parents

    @staticmethod
    def _reduce_types(
        graph_types: set[str],
    ) -> set[str]:

        graph_types = set(graph_types)

        if "COMPANY" in graph_types:
            graph_types.discard("ORGANIZATION")

        if "EMPIRE" in graph_types:
            graph_types.discard("STATE")

        if "KINGDOM" in graph_types:
            graph_types.discard("STATE")

        return graph_types