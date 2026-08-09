from __future__ import annotations

"""
GeoGraphQA Resolver Domain Models

Single source of truth for all resolver models.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True, frozen=True)
class Candidate:
    wikidata_id: str
    label: str
    description: str = ""
    aliases: tuple[str, ...] = ()
    ontology_types: frozenset[str] = frozenset()
    search_rank: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass(slots=True, frozen=True)
class SemanticScore:
    lexical: float = 0.0
    alias: float = 0.0
    ontology: float = 0.0
    context: float = 0.0
    search_rank: float = 0.0

    @property
    def total(self) -> float:
        return (
            self.lexical
            + self.alias
            + self.ontology
            + self.context
            + self.search_rank
        )


@dataclass(slots=True, frozen=True)
class RankedCandidate:
    candidate: Candidate
    score: SemanticScore
    rank: int = 1


@dataclass(slots=True, frozen=True)
class ConfidenceDecision:
    accepted: bool
    confidence: float
    reason: str = ""


@dataclass(slots=True)
class ResolutionStatistics:
    searched: int = 0
    ranked: int = 0
    accepted: int = 0
    rejected: int = 0

    @property
    def acceptance_rate(self) -> float:
        if self.searched == 0:
            return 0.0
        return self.accepted / self.searched

    def reset(self) -> None:
        self.searched = 0
        self.ranked = 0
        self.accepted = 0
        self.rejected = 0