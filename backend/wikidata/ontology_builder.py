from __future__ import annotations

"""
Ontology Builder

Builds a persistent ontology cache from Wikidata.

Workflow
--------
Entity QID
    ↓
CachedWikidataClient.get_types()
    ↓
WikidataOntologyResolver.resolve_types()
    ↓
OntologyCache.put()

After the first build, ontology resolution becomes
a local disk lookup instead of repeated API traversal.
"""

import logging
from typing import Iterable

from backend.wikidata.cached_client import CachedWikidataClient
from backend.wikidata.ontology_cache import OntologyCache
from backend.wikidata.wikidata_ontology import WikidataOntologyResolver

logger = logging.getLogger(__name__)


class OntologyBuilder:

    def __init__(
        self,
        client: CachedWikidataClient | None = None,
        cache: OntologyCache | None = None,
    ) -> None:

        self.client = client or CachedWikidataClient()
        self.cache = cache or OntologyCache()

        self.resolver = WikidataOntologyResolver(
            client=self.client
        )

    def build(
        self,
        wikidata_ids: Iterable[str],
        *,
        overwrite: bool = False,
    ) -> None:
        """
        Build ontology cache for a collection of QIDs.
        """

        count = 0

        for qid in wikidata_ids:

            if not overwrite and self.cache.exists(qid):
                continue

            try:
                graph_types = self.resolver.resolve_types(qid)

                self.cache.put(
                    qid,
                    graph_types,
                )

                count += 1

                logger.info(
                    "Cached ontology %s -> %s",
                    qid,
                    sorted(graph_types),
                )

            except Exception:
                logger.exception(
                    "Failed building ontology for %s",
                    qid,
                )

        logger.info(
            "Ontology build complete (%d entities).",
            count,
        )

    def build_from_search_results(
        self,
        search_results: list[dict],
        *,
        overwrite: bool = False,
    ) -> None:
        """
        Build ontology cache directly from Wikidata
        search results.
        """

        qids = [
            item["id"]
            for item in search_results
            if "id" in item
        ]

        self.build(
            qids,
            overwrite=overwrite,
        )

    def rebuild(
        self,
        wikidata_ids: Iterable[str],
    ) -> None:
        """
        Force rebuild.
        """

        self.build(
            wikidata_ids,
            overwrite=True,
        )

    def statistics(self) -> dict[str, int]:
        return self.cache.stats()

    def close(self) -> None:
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(
        self,
        exc_type,
        exc,
        tb,
    ):
        self.close()