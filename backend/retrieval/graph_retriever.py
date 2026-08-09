from __future__ import annotations

"""
GeoGraphQA Prototype Graph Retriever

Features:
- Local graph JSON retrieval
- Relationship-aware retrieval
- Entity-aware retrieval
- Human-readable relationship names
- Wikidata fallback
- Exact-label preference for Wikidata
"""

from dataclasses import dataclass
from pathlib import Path
import json
import re
from typing import Any

from backend.wikidata.wikidata_client import WikidataClient


@dataclass(slots=True)
class GraphSearchResult:

    title: str
    score: float
    text: str
    graph: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:

        return {
            "title": self.title,
            "score": self.score,
            "text": self.text,
            "graph": self.graph,
        }


class GraphRetriever:

    def __init__(
        self,
        store_dir: str | Path = "datasets/graph",
        wikidata_client: WikidataClient | None = None,
    ) -> None:

        self.store_dir = Path(store_dir)

        self.wikidata = (
            wikidata_client
            or WikidataClient()
        )

    # ======================================================
    # PUBLIC API
    # ======================================================

    def search(
        self,
        query: str,
        k: int = 5,
    ) -> list[dict[str, Any]]:

        return [
            result.to_dict()
            for result in self.retrieve(
                query=query,
                top_k=k,
            )
        ]

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[GraphSearchResult]:

        local_results = self._search_local_graph(
            query=query,
            top_k=top_k,
        )

        if local_results:
            return local_results

        return self._search_wikidata(
            query=query,
            top_k=top_k,
        )

    # ======================================================
    # LOCAL GRAPH
    # ======================================================

    def _search_local_graph(
        self,
        query: str,
        top_k: int,
    ) -> list[GraphSearchResult]:

        if not self.store_dir.exists():
            return []

        query_tokens = self._tokenize(query)

        if not query_tokens:
            return []

        results = []

        for path in self.store_dir.glob("*.json"):

            try:

                with open(
                    path,
                    "r",
                    encoding="utf-8",
                ) as fp:

                    graph = json.load(fp)

            except (
                OSError,
                json.JSONDecodeError,
            ):

                continue

            score = self._graph_score(
                graph,
                query_tokens,
            )

            if score <= 0:
                continue

            text = self._build_context(
                graph,
                query,
            )

            results.append(
                GraphSearchResult(
                    title=graph.get(
                        "source_title",
                        path.stem,
                    ),
                    score=score,
                    text=text,
                    graph=graph,
                )
            )

        results.sort(
            key=lambda result: result.score,
            reverse=True,
        )

        return results[:top_k]

    # ======================================================
    # GRAPH SCORE
    # ======================================================

    def _graph_score(
        self,
        graph: dict[str, Any],
        query_tokens: set[str],
    ) -> float:

        score = 0.0

        title = graph.get(
            "source_title",
            "",
        )

        score += (
            3.0
            * len(
                query_tokens
                & self._tokenize(title)
            )
        )

        nodes = graph.get(
            "nodes",
            [],
        )

        for node in nodes:

            properties = node.get(
                "properties",
                {},
            )

            text = " ".join(
                [
                    str(
                        node.get(
                            "name",
                            "",
                        )
                    ),
                    str(
                        node.get(
                            "node_type",
                            "",
                        )
                    ),
                    str(
                        properties.get(
                            "description",
                            "",
                        )
                    ),
                ]
            )

            matches = (
                query_tokens
                & self._tokenize(text)
            )

            score += (
                2.0
                * len(matches)
            )

        relationships = graph.get(
            "relationships",
            [],
        )

        lookup = self._build_node_lookup(
            nodes
        )

        for relationship in relationships:

            source = lookup.get(
                relationship.get(
                    "source_id"
                ),
                "",
            )

            target = lookup.get(
                relationship.get(
                    "target_id"
                ),
                "",
            )

            relation = str(
                relationship.get(
                    "relation_type",
                    "",
                )
            )

            text = (
                f"{source} "
                f"{relation} "
                f"{target}"
            )

            matches = (
                query_tokens
                & self._tokenize(text)
            )

            score += (
                3.0
                * len(matches)
            )

        return score

    # ======================================================
    # CONTEXT BUILDER
    # ======================================================

    def _build_context(
        self,
        graph: dict[str, Any],
        query: str,
    ) -> str:

        nodes = graph.get(
            "nodes",
            [],
        )

        relationships = graph.get(
            "relationships",
            [],
        )

        lookup = self._build_node_lookup(
            nodes
        )

        query_tokens = self._tokenize(
            query
        )

        # --------------------------------------------------
        # Determine whether this is a relationship question
        # --------------------------------------------------

        relationship_question = self._is_relationship_question(
            query
        )

        relevant_nodes = []

        for node in nodes:

            name = str(
                node.get(
                    "name",
                    "",
                )
            )

            description = str(
                node.get(
                    "properties",
                    {},
                ).get(
                    "description",
                    "",
                )
                or ""
            )

            tokens = self._tokenize(
                f"{name} {description}"
            )

            if query_tokens & tokens:

                relevant_nodes.append(
                    node
                )

        # --------------------------------------------------
        # Relationship question
        # --------------------------------------------------

        if relationship_question:

            relevant_relationships = []

            for relationship in relationships:

                source = lookup.get(
                    relationship.get(
                        "source_id"
                    ),
                    str(
                        relationship.get(
                            "source_id"
                        )
                    ),
                )

                target = lookup.get(
                    relationship.get(
                        "target_id"
                    ),
                    str(
                        relationship.get(
                            "target_id"
                        )
                    ),
                )

                relation = str(
                    relationship.get(
                        "relation_type",
                        "",
                    )
                )

                relation_text = (
                    f"{source} "
                    f"{relation} "
                    f"{target}"
                )

                if (
                    query_tokens
                    & self._tokenize(
                        relation_text
                    )
                ):

                    relevant_relationships.append(
                        (
                            source,
                            relation,
                            target,
                        )
                    )

            # If we couldn't narrow it down,
            # return relationships involving
            # the entities mentioned in the query.

            if not relevant_relationships:

                for relationship in relationships:

                    source = lookup.get(
                        relationship.get(
                            "source_id"
                        ),
                        "",
                    )

                    target = lookup.get(
                        relationship.get(
                            "target_id"
                        ),
                        "",
                    )

                    if (
                        self._tokenize(source)
                        & query_tokens
                        or
                        self._tokenize(target)
                        & query_tokens
                    ):

                        relevant_relationships.append(
                            (
                                source,
                                str(
                                    relationship.get(
                                        "relation_type",
                                        "",
                                    )
                                ),
                                target,
                            )
                        )

            lines = []

            for (
                source,
                relation,
                target,
            ) in relevant_relationships:

                lines.append(
                    f"{source} "
                    f"--[{relation}]--> "
                    f"{target}"
                )

            if lines:

                return (
                    "Relevant graph relationships:\n"
                    + "\n".join(
                        f"- {line}"
                        for line in dict.fromkeys(
                            lines
                        )
                    )
                )

        # --------------------------------------------------
        # Entity question
        # --------------------------------------------------

        lines = []

        for node in relevant_nodes:

            name = node.get(
                "name",
                "",
            )

            node_type = node.get(
                "node_type",
                "",
            )

            description = node.get(
                "properties",
                {},
            ).get(
                "description",
                "",
            )

            lines.append(
                f"Entity: {name}"
            )

            if node_type:

                lines.append(
                    f"Type: {node_type}"
                )

            if description:

                lines.append(
                    f"Description: "
                    f"{description}"
                )

        # --------------------------------------------------
        # Fallback to complete graph
        # --------------------------------------------------

        if not lines:

            title = graph.get(
                "source_title",
                "",
            )

            lines.append(
                f"Source: {title}"
            )

        return "\n".join(lines)

    # ======================================================
    # NODE LOOKUP
    # ======================================================

    @staticmethod
    def _build_node_lookup(
        nodes: list[dict[str, Any]],
    ) -> dict[str, str]:

        lookup = {}

        for node in nodes:

            name = node.get(
                "name",
                "",
            )

            node_id = node.get(
                "node_id"
            )

            if node_id:

                lookup[
                    str(node_id)
                ] = str(name)

            properties = node.get(
                "properties",
                {},
            )

            wikidata_id = properties.get(
                "wikidata_id"
            )

            if wikidata_id:

                lookup[
                    str(wikidata_id)
                ] = str(name)

        return lookup

    # ======================================================
    # RELATIONSHIP QUESTION DETECTION
    # ======================================================

    @staticmethod
    def _is_relationship_question(
        query: str,
    ) -> bool:

        query = query.lower()

        relationship_terms = [
            "border",
            "borders",
            "relationship",
            "related",
            "connected",
            "member",
            "member of",
            "capital",
            "capital of",
            "associated",
            "linked",
            "between",
            "belongs",
            "part of",
            "include",
            "includes",
        ]

        return any(
            term in query
            for term in relationship_terms
        )

    # ======================================================
    # WIKIDATA FALLBACK
    # ======================================================

    def _search_wikidata(
        self,
        query: str,
        top_k: int,
    ) -> list[GraphSearchResult]:

        entity_query = self._clean_question(
            query
        )

        if not entity_query:
            return []

        try:

            candidates = self.wikidata.search(
                entity_query,
                limit=top_k,
            )

        except Exception:

            return []

        if not candidates:
            return []

        # --------------------------------------------------
        # Prefer exact label
        # --------------------------------------------------

        normalized_query = (
            self._normalize_text(
                entity_query
            )
        )

        exact = []

        for candidate in candidates:

            label = (
                candidate.get(
                    "display",
                    {},
                )
                .get(
                    "label",
                    {},
                )
                .get(
                    "value",
                    candidate.get(
                        "label",
                        "",
                    ),
                )
            )

            if (
                self._normalize_text(
                    label
                )
                == normalized_query
            ):

                exact.append(
                    candidate
                )

        if exact:

            candidates = exact

        results = []

        for candidate in candidates:

            wikidata_id = candidate.get(
                "id"
            )

            if not wikidata_id:
                continue

            label = (
                candidate.get(
                    "display",
                    {},
                )
                .get(
                    "label",
                    {},
                )
                .get(
                    "value",
                    candidate.get(
                        "label",
                        entity_query,
                    ),
                )
            )

            description = (
                candidate.get(
                    "display",
                    {},
                )
                .get(
                    "description",
                    {},
                )
                .get(
                    "value",
                    candidate.get(
                        "description",
                        "",
                    ),
                )
            )

            graph = {
                "source_title": (
                    f"Wikidata: {label}"
                ),
                "nodes": [
                    {
                        "node_id": wikidata_id,
                        "name": label,
                        "node_type": "ENTITY",
                        "properties": {
                            "wikidata_id": wikidata_id,
                            "description": description,
                            "source": "Wikidata",
                        },
                    }
                ],
                "relationships": [],
            }

            text = (
                f"Entity: {label}\n"
                f"Wikidata ID: {wikidata_id}"
            )

            if description:

                text += (
                    f"\nDescription: "
                    f"{description}"
                )

            results.append(
                GraphSearchResult(
                    title=f"Wikidata: {label}",
                    score=1.0,
                    text=text,
                    graph=graph,
                )
            )

        return results[:top_k]

    # ======================================================
    # QUESTION CLEANING
    # ======================================================

    @staticmethod
    def _clean_question(
        question: str,
    ) -> str:

        cleaned = question.strip()

        patterns = [
            r"^who\s+is\s+",
            r"^what\s+is\s+",
            r"^what\s+are\s+",
            r"^where\s+is\s+",
            r"^where\s+are\s+",
            r"^when\s+was\s+",
            r"^when\s+did\s+",
            r"^tell\s+me\s+about\s+",
            r"^information\s+about\s+",
        ]

        for pattern in patterns:

            cleaned = re.sub(
                pattern,
                "",
                cleaned,
                flags=re.IGNORECASE,
            )

        cleaned = re.sub(
            r"[?!.]+$",
            "",
            cleaned,
        )

        return cleaned.strip()

    # ======================================================
    # NORMALIZATION
    # ======================================================

    @staticmethod
    def _normalize_text(
        text: str,
    ) -> str:

        return re.sub(
            r"[^a-z0-9]+",
            " ",
            text.lower(),
        ).strip()

    # ======================================================
    # TOKENIZATION
    # ======================================================

    @staticmethod
    def _tokenize(
        text: str,
    ) -> set[str]:

        words = re.findall(
            r"[a-zA-Z0-9]+",
            text.lower(),
        )

        stop_words = {
            "the",
            "is",
            "are",
            "was",
            "were",
            "of",
            "in",
            "on",
            "at",
            "to",
            "for",
            "and",
            "or",
            "a",
            "an",
            "what",
            "who",
            "where",
            "when",
            "how",
            "why",
            "does",
            "do",
            "did",
            "tell",
            "me",
            "about",
            "please",
        }

        return {
            word
            for word in words
            if (
                word not in stop_words
                and len(word) > 1
            )
        }

    # ======================================================
    # CLEANUP
    # ======================================================

    def close(self) -> None:

        self.wikidata.close()