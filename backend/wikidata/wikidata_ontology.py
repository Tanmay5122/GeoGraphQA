from __future__ import annotations

from backend.wikidata.wikidata_client import WikidataClient
from backend.wikidata.wikidata_type_mapper import WikidataTypeMapper


class WikidataOntologyResolver:
    """
    Resolves Wikidata entities into GeoGraphQA semantic types.

    Strategy:
        1. Inspect direct P31/P279 types.
        2. If known GeoGraphQA types are found, return immediately.
        3. Only traverse unknown ontology nodes when direct
           classification fails.
        4. Stop each traversal branch at the nearest known type.

    This prevents broad ancestor types from contaminating
    otherwise precise classifications.
    """

    def __init__(
        self,
        client: WikidataClient,
        max_depth: int = 2,
    ) -> None:

        self.client = client
        self.max_depth = max_depth

        self._resolution_cache: dict[
            str,
            set[str],
        ] = {}

        self._parent_cache: dict[
            str,
            list[str],
        ] = {}

    def resolve_types(
        self,
        wikidata_id: str,
    ) -> set[str]:

        cached = self._resolution_cache.get(
            wikidata_id
        )

        if cached is not None:
            return cached

        entity_types = self.client.get_types(
            wikidata_id
        )

        instance_of = entity_types.get(
            "instance_of",
            [],
        )

        subclass_of = entity_types.get(
            "subclass_of",
            [],
        )

        # ==================================================
        # STAGE 1 — DIRECT SEMANTIC CLASSIFICATION
        # ==================================================

        direct_types = (
            WikidataTypeMapper.map_types(
                instance_of,
                subclass_of,
            )
        )

        # If Wikidata already gives us useful semantic
        # information, do NOT walk farther up the ontology.
        if direct_types:

            result = self._reduce_types(
                direct_types
            )

            self._resolution_cache[
                wikidata_id
            ] = result

            return result

        # ==================================================
        # STAGE 2 — ONTOLOGY FALLBACK
        # ==================================================

        ontology_nodes = list(
            dict.fromkeys(
                instance_of
                + subclass_of
            )
        )

        resolved: set[str] = set()

        for node_id in ontology_nodes:

            resolved.update(
                self._traverse(
                    node_id=node_id,
                    depth=0,
                    path=set(),
                )
            )

        result = self._reduce_types(
            resolved
        )

        self._resolution_cache[
            wikidata_id
        ] = result

        return result

    def _traverse(
        self,
        node_id: str,
        depth: int,
        path: set[str],
    ) -> set[str]:

        if depth > self.max_depth:
            return set()

        if node_id in path:
            return set()

        # ==================================================
        # Known ontology root
        # ==================================================

        mapped_type = (
            WikidataTypeMapper.TYPE_MAP.get(
                node_id
            )
        )

        if mapped_type:
            return {mapped_type}

        # Prevent cycles.
        new_path = path | {node_id}

        parents = self._get_parents(
            node_id
        )

        resolved: set[str] = set()

        for parent_id in parents:

            resolved.update(
                self._traverse(
                    node_id=parent_id,
                    depth=depth + 1,
                    path=new_path,
                )
            )

        return resolved

    def _get_parents(
        self,
        node_id: str,
    ) -> list[str]:

        cached = self._parent_cache.get(
            node_id
        )

        if cached is not None:
            return cached

        entity_types = self.client.get_types(
            node_id
        )

        # For ontology traversal P279 is preferred.
        #
        # P31 is retained only as a fallback because some
        # Wikidata ontology nodes are inconsistently modeled.
        subclass_of = entity_types.get(
            "subclass_of",
            [],
        )

        instance_of = entity_types.get(
            "instance_of",
            [],
        )

        if subclass_of:
            parents = subclass_of
        else:
            parents = instance_of

        parents = list(
            dict.fromkeys(parents)
        )

        self._parent_cache[
            node_id
        ] = parents

        return parents

    @staticmethod
    def _reduce_types(
        types: set[str],
    ) -> set[str]:
        """
        Removes redundant broad types when a more specific
        GeoGraphQA type is already available.
        """

        if not types:
            return set()

        result = set(types)

        # COMPANY is more specific than ORGANIZATION.
        if "COMPANY" in result:
            result.discard(
                "ORGANIZATION"
            )

        # EMPIRE is more specific than STATE.
        if "EMPIRE" in result:
            result.discard(
                "STATE"
            )

        # KINGDOM is more specific than STATE.
        if "KINGDOM" in result:
            result.discard(
                "STATE"
            )

        return result