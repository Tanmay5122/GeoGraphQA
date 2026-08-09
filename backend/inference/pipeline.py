from __future__ import annotations

"""
GeoGraphQA Question Answering Pipeline.

Supports:
- Simple GraphRetriever
- Existing retrievers exposing search()
- Existing QA models exposing predict()
- Basic fallback answering when no QA model is available
"""

from typing import Any


class GeoGraphQA:

    def __init__(
        self,
        retriever,
        qa_model=None,
    ):

        self.retriever = retriever
        self.qa = qa_model

    # ======================================================
    # ASK
    # ======================================================

    def ask(
        self,
        question: str,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:

        docs = self._retrieve(
            question,
            top_k,
        )

        candidates = []

        for doc in docs:

            context = self._get_context(
                doc
            )

            # ----------------------------------------------
            # Use actual QA model if available
            # ----------------------------------------------

            if self.qa is not None:

                try:

                    answer, qa_conf = (
                        self.qa.predict(
                            question,
                            context,
                        )
                    )

                except Exception:

                    answer = self._fallback_answer(
                        question,
                        context,
                    )

                    qa_conf = 0.5

            # ----------------------------------------------
            # Prototype fallback
            # ----------------------------------------------

            else:

                answer = self._fallback_answer(
                    question,
                    context,
                )

                qa_conf = 0.5

            retrieval_score = float(
                doc.get(
                    "score",
                    0.0,
                )
            )

            # Normalize simple graph score.
            normalized_retrieval = min(
                retrieval_score / 10.0,
                1.0,
            )

            final_score = (
                0.6 * normalized_retrieval
                + 0.4 * float(qa_conf)
            )

            candidates.append(
                {
                    "answer": answer,
                    "confidence": float(qa_conf),
                    "retrieval_score": retrieval_score,
                    "final_score": final_score,
                    "title": doc.get(
                        "title",
                        "Unknown",
                    ),
                    "context": context,
                }
            )

        candidates.sort(
            key=lambda x: x["final_score"],
            reverse=True,
        )

        return candidates

    # ======================================================
    # RETRIEVAL ADAPTER
    # ======================================================

    def _retrieve(
        self,
        question: str,
        top_k: int,
    ) -> list[dict[str, Any]]:

        # --------------------------------------------------
        # Existing retriever.search()
        # --------------------------------------------------

        if hasattr(
            self.retriever,
            "search",
        ):

            results = self.retriever.search(
                question,
                k=top_k,
            )

            return [
                self._normalize_result(
                    result
                )
                for result in results
            ]

        # --------------------------------------------------
        # Existing/new retriever.retrieve()
        # --------------------------------------------------

        if hasattr(
            self.retriever,
            "retrieve",
        ):

            results = self.retriever.retrieve(
                question,
                top_k=top_k,
            )

            return [
                self._normalize_result(
                    result
                )
                for result in results
            ]

        raise TypeError(
            "Retriever must expose "
            "'search()' or 'retrieve()'."
        )

    # ======================================================
    # RESULT NORMALIZATION
    # ======================================================

    @staticmethod
    def _normalize_result(
        result,
    ) -> dict[str, Any]:

        # GraphSearchResult
        if hasattr(
            result,
            "to_dict",
        ):

            result = result.to_dict()

        # Dictionary
        if isinstance(
            result,
            dict,
        ):

            return result

        # Tuple: (payload, score)
        if (
            isinstance(result, tuple)
            and len(result) == 2
        ):

            payload, score = result

            if isinstance(
                payload,
                dict,
            ):

                output = dict(payload)
                output.setdefault(
                    "score",
                    score,
                )

                return output

            return {
                "text": str(payload),
                "score": float(score),
                "title": "Unknown",
            }

        return {
            "text": str(result),
            "score": 1.0,
            "title": "Unknown",
        }

    # ======================================================
    # CONTEXT
    # ======================================================

    @staticmethod
    def _get_context(
        doc: dict[str, Any],
    ) -> str:

        if doc.get("text"):
            return str(
                doc["text"]
            )

        graph = doc.get(
            "graph"
        )

        if graph:

            return GeoGraphQA._graph_to_text(
                graph
            )

        return str(doc)

    # ======================================================
    # GRAPH → TEXT
    # ======================================================

    @staticmethod
    def _graph_to_text(
        graph: dict[str, Any],
    ) -> str:

        lines = []

        title = graph.get(
            "source_title"
        )

        if title:
            lines.append(
                f"Source: {title}"
            )

        nodes = graph.get(
            "nodes",
            [],
        )

        if nodes:

            lines.append(
                "\nEntities:"
            )

            for node in nodes:

                name = node.get(
                    "name",
                    "",
                )

                node_type = node.get(
                    "node_type",
                    "",
                )

                lines.append(
                    f"- {name} "
                    f"({node_type})"
                )

                properties = node.get(
                    "properties",
                    {},
                )

                description = properties.get(
                    "description"
                )

                if description:
                    lines.append(
                        f"  Description: "
                        f"{description}"
                    )

        relationships = graph.get(
            "relationships",
            [],
        )

        if relationships:

            node_lookup = {
                node.get("node_id"): node
                for node in nodes
            }

            lines.append(
                "\nRelationships:"
            )

            for rel in relationships:

                source = node_lookup.get(
                    rel.get("source_id"),
                    {},
                )

                target = node_lookup.get(
                    rel.get("target_id"),
                    {},
                )

                lines.append(
                    f"- "
                    f"{source.get('name', rel.get('source_id'))}"
                    f" --[{rel.get('relation_type')}]--> "
                    f"{target.get('name', rel.get('target_id'))}"
                )

        return "\n".join(
            lines
        )

    # ======================================================
    # SIMPLE FALLBACK ANSWER
    # ======================================================

    @staticmethod
    def _fallback_answer(
        question: str,
        context: str,
    ) -> str:

        if not context.strip():
            return (
                "I could not find relevant "
                "information in the knowledge graph."
            )

        # For the basic prototype, return the
        # graph evidence rather than hallucinating.
        return (
            "Based on the knowledge graph:\n\n"
            + context
        )