import re


class TextCleaner:
    """
    Cleans Wikipedia article text before chunking.
    """

    @staticmethod
    def clean(text: str) -> str:

        if not text:
            return ""

        # Normalize whitespace
        text = re.sub(r"\s+", " ", text)

        # Remove citation markers
        text = re.sub(r"\[[0-9]+\]", "", text)

        # Remove multiple spaces
        text = re.sub(r" +", " ", text)

        return text.strip()