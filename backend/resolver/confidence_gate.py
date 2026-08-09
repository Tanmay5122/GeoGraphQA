from __future__ import annotations

"""
GeoGraphQA Confidence Gate

Decides whether the highest ranked candidate should be accepted.
"""

from backend.resolver.candidate import (
    ConfidenceDecision,
    RankedCandidate,
)


class ConfidenceGate:

    def __init__(
        self,
        minimum_score: float = 0.65,
        minimum_gap: float = 0.10,
    ) -> None:
        self.minimum_score = minimum_score
        self.minimum_gap = minimum_gap

    def evaluate(
        self,
        best: RankedCandidate | None,
        ranked: list[RankedCandidate],
    ) -> ConfidenceDecision:

        if best is None:
            return ConfidenceDecision(
                accepted=False,
                confidence=0.0,
                reason="No candidate found",
            )

        score = best.score.total
        gap = self.confidence_gap(ranked)

        if score < self.minimum_score:
            return ConfidenceDecision(
                accepted=False,
                confidence=score,
                reason="Score below threshold",
            )

        if len(ranked) > 1 and gap < self.minimum_gap:
            return ConfidenceDecision(
                accepted=False,
                confidence=score,
                reason="Ambiguous candidates",
            )

        return ConfidenceDecision(
            accepted=True,
            confidence=score,
            reason="Accepted",
        )

    @staticmethod
    def confidence_gap(
        ranked: list[RankedCandidate],
    ) -> float:

        if not ranked:
            return 0.0

        if len(ranked) == 1:
            return ranked[0].score.total

        return ranked[0].score.total - ranked[1].score.total

    def __call__(
        self,
        best: RankedCandidate | None,
        ranked: list[RankedCandidate],
    ) -> ConfidenceDecision:
        return self.evaluate(best, ranked)