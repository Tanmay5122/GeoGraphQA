from __future__ import annotations

import spacy
from spacy.language import Language

from backend.models.graph_models import GraphNode
from backend.graph.id_utils import create_node_id
from backend.models.article import Article


class EntityExtractor:
    """
    Extracts candidate graph entities from Wikipedia articles
    using spaCy Named Entity Recognition.
    """

    SPACY_TO_GRAPH_TYPE = {
        "GPE": "LOCATION",
        "LOC": "LOCATION",
        "ORG": "ORGANIZATION",
        "PERSON": "PERSON",
        "EVENT": "EVENT",
        "FAC": "LOCATION",
    }

    def __init__(
        self,
        model_name: str = "en_core_web_sm",
    ) -> None:
        self.nlp: Language = spacy.load(model_name)

    def extract(
        self,
        article: Article,
    ) -> list[GraphNode]:

        doc = self.nlp(article.text)

        entities: dict[str, GraphNode] = {}

        for ent in doc.ents:

            graph_type = self.SPACY_TO_GRAPH_TYPE.get(
                ent.label_
            )

            if graph_type is None:
                continue

            name = self._normalize_name(ent.text)

            if not self._is_valid(name):
                continue

            node_id = create_node_id(
                name,
                graph_type,
            )

            if node_id in entities:
                continue

            entities[node_id] = GraphNode(
                node_id=node_id,
                name=name,
                node_type=graph_type,
                properties={
                    "source": article.title,
                    "spacy_label": ent.label_,
                },
            )

        return list(entities.values())

    @staticmethod
    def _normalize_name(name: str) -> str:
        return " ".join(name.split()).strip()

    @staticmethod
    def _is_valid(name: str) -> bool:

        if len(name) < 2:
            return False

        if name.isdigit():
            return False

        return True