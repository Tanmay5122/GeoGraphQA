from __future__ import annotations

import spacy
from spacy.language import Language


class ContextExtractor:
    """
    Extracts local sentence-level context around an entity mention.
    """

    def __init__(
        self,
        model_name: str = "en_core_web_sm",
        window: int = 1,
    ) -> None:
        self.nlp: Language = spacy.load(model_name)
        self.window = window

    def extract(
        self,
        text: str,
        entity_name: str,
    ) -> str | None:

        if not text or not entity_name:
            return None

        doc = self.nlp(text)

        sentences = list(doc.sents)

        entity_lower = entity_name.casefold()

        for index, sentence in enumerate(sentences):

            if entity_lower not in sentence.text.casefold():
                continue

            start = max(
                0,
                index - self.window,
            )

            end = min(
                len(sentences),
                index + self.window + 1,
            )

            return " ".join(
                sent.text.strip()
                for sent in sentences[start:end]
            )

        return None