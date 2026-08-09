from __future__ import annotations

"""
GeoGraphQA Resolver Configuration

Central configuration for the entity resolver.
"""

from dataclasses import dataclass


@dataclass(slots=True)
class ResolverConfig:
    # Candidate search
    search_limit: int = 5

    # Semantic ranker weights (should sum to 1.0)
    lexical_weight: float = 0.45
    alias_weight: float = 0.20
    ontology_weight: float = 0.15
    context_weight: float = 0.10
    search_rank_weight: float = 0.10

    # Confidence gate
    minimum_score: float = 0.65
    minimum_gap: float = 0.10

    # Ontology traversal
    ontology_max_depth: int = 2

    # Cache
    use_disk_cache: bool = True
    use_memory_cache: bool = True

    # Networking
    request_timeout: int = 20
    max_retries: int = 5

    # Logging
    verbose: bool = False

    def validate(self) -> None:
        total = (
            self.lexical_weight
            + self.alias_weight
            + self.ontology_weight
            + self.context_weight
            + self.search_rank_weight
        )
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                f"Semantic weights must sum to 1.0 (got {total:.3f})"
            )

        if self.search_limit < 1:
            raise ValueError("search_limit must be >= 1")

        if not 0.0 <= self.minimum_score <= 1.0:
            raise ValueError("minimum_score must be in [0,1]")

        if self.minimum_gap < 0.0:
            raise ValueError("minimum_gap must be >= 0")

    @classmethod
    def default(cls) -> "ResolverConfig":
        cfg = cls()
        cfg.validate()
        return cfg