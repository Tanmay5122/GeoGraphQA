from __future__ import annotations

"""
GeoGraphQA Wikidata Downloader

Downloads and caches Wikidata entities for offline use.

Workflow
--------
Search term
    ↓
CachedWikidataClient.search()
    ↓
EntityCache
    ↓
OntologyBuilder
"""

import logging
from typing import Iterable

from backend.wikidata.cached_client import CachedWikidataClient
from backend.wikidata.ontology_builder import OntologyBuilder

logger = logging.getLogger(__name__)


class WikidataDownloader:

    def __init__(
        self,
        client: CachedWikidataClient | None = None,
    ) -> None:

        self.client = client or CachedWikidataClient()
        self.ontology_builder = OntologyBuilder(
            client=self.client,
        )

    def download(
        self,
        name: str,
    ) -> str | None:
        """
        Download a single entity by name.

        Returns the Wikidata QID if successful.
        """

        results = self.client.search(
            name,
            limit=1,
        )

        if not results:
            logger.warning(
                "No Wikidata result for '%s'",
                name,
            )
            return None

        qid = results[0]["id"]

        entity = self.client.get_entity(
            qid,
        )

        if entity is None:
            logger.warning(
                "Failed downloading %s",
                qid,
            )
            return None

        self.ontology_builder.build(
            [qid],
        )

        logger.info(
            "Downloaded %s (%s)",
            name,
            qid,
        )

        return qid

    def download_many(
        self,
        names: Iterable[str],
    ) -> list[str]:

        downloaded: list[str] = []

        for name in names:

            qid = self.download(
                name,
            )

            if qid:
                downloaded.append(
                    qid,
                )

        return downloaded

    def warm_cache(
        self,
        names: Iterable[str],
    ) -> None:
        """
        Populate search cache, entity cache
        and ontology cache.
        """

        self.download_many(
            names,
        )

    def close(
        self,
    ) -> None:
        self.client.close()

    def __enter__(
        self,
    ):
        return self

    def __exit__(
        self,
        exc_type,
        exc,
        tb,
    ):
        self.close()


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
    )

    downloader = WikidataDownloader()

    downloader.warm_cache(
        [
            "India",
            "Pakistan",
            "China",
            "Russia",
            "United States",
            "BRICS",
            "NATO",
            "United Nations",
        ]
    )

    print("Cache warm-up complete.")