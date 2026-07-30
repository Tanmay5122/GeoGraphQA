import re


class TextCleaner:
    """Utility class for cleaning article text."""

    @staticmethod
    def clean(text: str) -> str:
        if not text:
            return ""

        # Replace multiple whitespaces/newlines with a single space
        text = re.sub(r"\s+", " ", text)

        # Remove citation markers like [1], [12]
        text = re.sub(r"\[\d+\]", "", text)

        return text.strip()