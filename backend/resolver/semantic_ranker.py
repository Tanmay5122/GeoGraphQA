from __future__ import annotations

"""
GeoGraphQA Semantic Ranker

Computes semantic similarity scores for Candidate objects.
"""

from difflib import SequenceMatcher

from backend.resolver.candidate import Candidate, SemanticScore


class SemanticRanker:

    def __init__(
        self,
        lexical_weight: float = 0.45,
        alias_weight: float = 0.20,
        ontology_weight: float = 0.15,
        context_weight: float = 0.10,
        search_rank_weight: float = 0.10,
    ) -> None:
        self.lexical_weight = lexical_weight
        self.alias_weight = alias_weight
        self.ontology_weight = ontology_weight
        self.context_weight = context_weight
        self.search_rank_weight = search_rank_weight

    @staticmethod
    def _similarity(a: str, b: str) -> float:
        return SequenceMatcher(
            None,
            a.casefold(),
            b.casefold(),
        ).ratio()

    def score(
        self,
        *,
        query: str,
        candidate: Candidate,
        expected_type: str | None = None,
        article_text: str = "",
    ) -> SemanticScore:

        lexical = self._similarity(query, candidate.label)

        alias = 0.0
        if candidate.aliases:
            alias = max(
                self._similarity(query, a)
                for a in candidate.aliases
            )

        ontology = 0.0
        if expected_type and expected_type in candidate.ontology_types:
            ontology = 1.0

        context = 0.0
        if article_text:
            label = candidate.label.casefold()
            if label in article_text.casefold():
                context = 1.0

        search_rank = max(
            0.0,
            1.0 - ((candidate.search_rank - 1) * 0.1),
        )

        return SemanticScore(
            lexical=lexical * self.lexical_weight,
            alias=alias * self.alias_weight,
            ontology=ontology * self.ontology_weight,
            context=context * self.context_weight,
            search_rank=search_rank * self.search_rank_weight,
        )