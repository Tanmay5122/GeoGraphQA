from __future__ import annotations

"""
GeoGraphQA Hybrid Retriever

Combines vector retrieval, knowledge graph retrieval and keyword retrieval.
Current implementation provides the orchestration layer so individual
retrievers can be swapped independently.
"""

from dataclasses import dataclass, field
import logging
from typing import Protocol, Any

logger = logging.getLogger(__name__)


class Retriever(Protocol):
    def retrieve(self, query: str, top_k: int = 5) -> list[Any]:
        ...


@dataclass(slots=True)
class RetrievalResult:
    source: str
    score: float
    payload: Any


@dataclass(slots=True)
class HybridResponse:
    query: str
    results: list[RetrievalResult] = field(default_factory=list)


class HybridRetriever:

    def __init__(
        self,
        *,
        vector_retriever: Retriever | None = None,
        graph_retriever: Retriever | None = None,
        keyword_retriever: Retriever | None = None,
    ) -> None:

        self.vector = vector_retriever
        self.graph = graph_retriever
        self.keyword = keyword_retriever

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
    ) -> HybridResponse:

        merged: list[RetrievalResult] = []

        merged.extend(
            self._collect(
                "vector",
                self.vector,
                query,
                top_k,
            )
        )

        merged.extend(
            self._collect(
                "graph",
                self.graph,
                query,
                top_k,
            )
        )

        merged.extend(
            self._collect(
                "keyword",
                self.keyword,
                query,
                top_k,
            )
        )

        merged.sort(
            key=lambda r: r.score,
            reverse=True,
        )

        dedup: list[RetrievalResult] = []
        seen: set[str] = set()

        for result in merged:
            key = repr(result.payload)

            if key in seen:
                continue

            seen.add(key)
            dedup.append(result)

            if len(dedup) >= top_k:
                break

        logger.info(
            "Hybrid retrieval returned %d result(s)",
            len(dedup),
        )

        return HybridResponse(
            query=query,
            results=dedup,
        )

    @staticmethod
    def _collect(
        source: str,
        retriever: Retriever | None,
        query: str,
        top_k: int,
    ) -> list[RetrievalResult]:

        if retriever is None:
            return []

        output: list[RetrievalResult] = []

        for item in retriever.retrieve(query, top_k):
            if isinstance(item, tuple) and len(item) == 2:
                payload, score = item
            else:
                payload, score = item, 1.0

            output.append(
                RetrievalResult(
                    source=source,
                    score=float(score),
                    payload=payload,
                )
            )

        return output   