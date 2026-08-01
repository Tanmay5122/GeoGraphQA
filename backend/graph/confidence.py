from __future__ import annotations

from dataclasses import dataclass

from .semantic_scorer import ScoreBreakdown


@dataclass(slots=True)
class ResolutionDecision:
    confidence: float
    resolved: bool


class ConfidenceGate:
    """
    Determines whether a candidate should be accepted.

    The threshold can later be learned or calibrated
    without modifying EntityResolver.
    """

    DEFAULT_THRESHOLD = 0.70

    def __init__(self, threshold: float | None = None):

        self.threshold = (
            threshold
            if threshold is not None
            else self.DEFAULT_THRESHOLD
        )

    def evaluate(
        self,
        score: ScoreBreakdown,
    ) -> ResolutionDecision:

        confidence = round(score.total, 3)

        return ResolutionDecision(
            confidence=confidence,
            resolved=confidence >= self.threshold,
        )