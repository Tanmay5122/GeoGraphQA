from __future__ import annotations

"""
GeoGraphQA Candidate Search

Searches Wikidata using the cached client and converts the results
into unified Candidate objects.
"""

from backend.resolver.candidate import Candidate
from backend.wikidata.cached_client import CachedWikidataClient
from backend.wikidata.ontology_cache import OntologyCache
from backend.wikidata.wikidata_ontology import WikidataOntologyResolver


class CandidateSearch:

    def __init__(
        self,
        client: CachedWikidataClient | None = None,
        ontology: WikidataOntologyResolver | None = None,
        ontology_cache: OntologyCache | None = None,
    ) -> None:

        self.client = client or CachedWikidataClient()

        self.ontology_cache = (
            ontology_cache
            or OntologyCache()
        )

        self.ontology = (
            ontology
            or WikidataOntologyResolver(
                client=self.client,
                ontology_cache=self.ontology_cache,
            )
        )

    def search(
        self,
        query: str,
        limit: int = 5,
    ) -> list[Candidate]:

        results = self.client.search(
            query,
            limit=limit,
        )

        candidates: list[Candidate] = []

        for rank, item in enumerate(results, start=1):

            qid = item["id"]

            graph_types = self.ontology_cache.get(qid)

            if graph_types is None:
                graph_types = self.ontology.resolve_types(qid)
                self.ontology_cache.put(
                    qid,
                    graph_types,
                )

            entity = self.client.get_entity(qid)

            aliases: list[str] = []

            if entity:

                for values in entity.get(
                    "aliases",
                    {},
                ).values():

                    for alias in values:

                        value = alias.get("value")

                        if value:
                            aliases.append(value)

            candidates.append(
                Candidate(
                    wikidata_id=qid,
                    label=item.get(
                        "label",
                        query,
                    ),
                    description=item.get(
                        "description",
                        "",
                    ),
                    aliases=tuple(
                        sorted(
                            set(aliases)
                        )
                    ),
                    ontology_types=frozenset(
                        graph_types
                    ),
                    search_rank=rank,
                    metadata={
                        "match": item.get(
                            "match"
                        ),
                        "display": item,
                    },
                )
            )

        return candidates

    def close(self) -> None:
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(
        self,
        exc_type,
        exc_val,
        exc_tb,
    ):
        self.close()