from __future__ import annotations

"""
GeoGraphQA Entity Resolver V2

Production resolver using the unified resolver stack.
"""

from backend.graph.entity_resolution_models import ResolvedEntity
from backend.graph.graph_models import GraphNode

from backend.resolver.candidate_ranker import CandidateRanker
from backend.resolver.candidate_search import CandidateSearch
from backend.resolver.confidence_gate import ConfidenceGate
from backend.resolver.semantic_ranker import SemanticRanker


class EntityResolverV2:

    def __init__(
        self,
        search: CandidateSearch | None = None,
        semantic_ranker: SemanticRanker | None = None,
        candidate_ranker: CandidateRanker | None = None,
        confidence_gate: ConfidenceGate | None = None,
    ) -> None:

        self.search = search or CandidateSearch()
        self.semantic_ranker = semantic_ranker or SemanticRanker()
        self.candidate_ranker = candidate_ranker or CandidateRanker()
        self.confidence_gate = confidence_gate or ConfidenceGate()

    def resolve(
        self,
        entity: GraphNode,
        *,
        article_text: str = "",
    ) -> ResolvedEntity:

        candidates = self.search.search(
            query=entity.name,
            limit=5,
        )

        ranked = self.candidate_ranker.rank(
            query=entity.name,
            candidates=candidates,
            semantic_ranker=self.semantic_ranker,
            expected_type=entity.node_type,
            article_text=article_text,
        )

        best = self.candidate_ranker.best(ranked)
        decision = self.confidence_gate(best, ranked)

        if best is None or not decision.accepted:
            return ResolvedEntity(
                original_name=entity.name,
                canonical_name=entity.name,
                entity_type=entity.node_type,
                entity_id=entity.node_id,
                wikidata_id=None,
                description=None,
                aliases=[],
                confidence=decision.confidence,
                resolved=False,
            )

        candidate = best.candidate

        resolved_type = (
            next(iter(candidate.ontology_types))
            if candidate.ontology_types
            else entity.node_type
        )

        return ResolvedEntity(
            original_name=entity.name,
            canonical_name=candidate.label,
            entity_type=resolved_type,
            entity_id=entity.node_id,
            wikidata_id=candidate.wikidata_id,
            description=candidate.description,
            aliases=list(candidate.aliases),
            confidence=decision.confidence,
            resolved=True,
        )

    def resolve_many(
        self,
        entities: list[GraphNode],
        *,
        article_text: str = "",
    ) -> list[ResolvedEntity]:

        return [
            self.resolve(
                entity,
                article_text=article_text,
            )
            for entity in entities
        ]

    def close(self) -> None:
        self.search.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()