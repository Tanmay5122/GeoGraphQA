from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass(slots=True)
class ScoreBreakdown:
    lexical: float = 0.0
    alias: float = 0.0
    semantic: float = 0.0
    context: float = 0.0
    search_rank: float = 0.0

    @property
    def total(self) -> float:
        return (
            self.lexical
            + self.alias
            + self.semantic
            + self.context
            + self.search_rank
        )


class SemanticScorer:
    """
    Scores a Wikidata candidate using multiple independent evidence sources.

    Final score is normalized to [0,1].
    """

    # ----------------------------
    # Weight configuration
    # ----------------------------

    LEXICAL_WEIGHT = 0.30
    ALIAS_WEIGHT = 0.15
    SEMANTIC_WEIGHT = 0.25
    CONTEXT_WEIGHT = 0.20
    SEARCH_RANK_WEIGHT = 0.10

    def score(
        self,
        *,
        query_name: str,
        candidate_label: str,
        aliases: List[str],
        expected_types: List[str],
        candidate_types: List[str],
        context_keywords: List[str],
        description: str,
        search_rank: int,
    ) -> ScoreBreakdown:

        breakdown = ScoreBreakdown()

        # ----------------------------
        # 1 Lexical score
        # ----------------------------

        if query_name.lower() == candidate_label.lower():
            breakdown.lexical = self.LEXICAL_WEIGHT

        # ----------------------------
        # 2 Alias score
        # ----------------------------

        alias_match = any(
            query_name.lower() == alias.lower()
            for alias in aliases
        )

        if alias_match:
            breakdown.alias = self.ALIAS_WEIGHT

        # ----------------------------
        # 3 Semantic compatibility
        # ----------------------------

        if expected_types and candidate_types:

            overlap = set(expected_types) & set(candidate_types)

            if overlap:
                breakdown.semantic = self.SEMANTIC_WEIGHT

        # ----------------------------
        # 4 Context score
        # ----------------------------

        description_lower = description.lower()

        matches = 0

        for keyword in context_keywords:
            if keyword.lower() in description_lower:
                matches += 1

        if context_keywords:
            ratio = matches / len(context_keywords)

            breakdown.context = (
                min(ratio, 1.0)
                * self.CONTEXT_WEIGHT
            )

        # ----------------------------
        # 5 Search rank score
        # ----------------------------

        if search_rank == 0:
            breakdown.search_rank = self.SEARCH_RANK_WEIGHT

        elif search_rank == 1:
            breakdown.search_rank = 0.08

        elif search_rank <= 3:
            breakdown.search_rank = 0.05

        else:
            breakdown.search_rank = 0.02

        return breakdown