from __future__ import annotations

"""
GeoGraphQA Candidate Ranker

Ranks Candidate objects using SemanticRanker.
"""

from backend.resolver.candidate import (
    Candidate,
    RankedCandidate,
    SemanticScore,
)
from backend.resolver.semantic_ranker import SemanticRanker


class CandidateRanker:

    def rank(
        self,
        *,
        query: str,
        candidates: list[Candidate],
        semantic_ranker: SemanticRanker,
        expected_type: str | None = None,
        article_text: str = "",
    ) -> list[RankedCandidate]:

        scored: list[RankedCandidate] = []

        for candidate in candidates:

            score: SemanticScore = semantic_ranker.score(
                query=query,
                candidate=candidate,
                expected_type=expected_type,
                article_text=article_text,
            )

            scored.append(
                RankedCandidate(
                    candidate=candidate,
                    score=score,
                    rank=0,
                )
            )

        scored.sort(
            key=lambda item: item.score.total,
            reverse=True,
        )

        ranked: list[RankedCandidate] = []

        for index, item in enumerate(scored, start=1):

            ranked.append(
                RankedCandidate(
                    candidate=item.candidate,
                    score=item.score,
                    rank=index,
                )
            )

        return ranked

    @staticmethod
    def best(
        ranked: list[RankedCandidate],
    ) -> RankedCandidate | None:

        if not ranked:
            return None

        return ranked[0]

    @staticmethod
    def confidence_gap(
        ranked: list[RankedCandidate],
    ) -> float:

        if not ranked:
            return 0.0

        if len(ranked) == 1:
            return ranked[0].score.total

        return (
            ranked[0].score.total
            - ranked[1].score.total
        )