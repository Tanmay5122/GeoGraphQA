"""
Parser for Wikipedia API responses.

Converts raw Wikipedia JSON into internal Article objects.
"""

from __future__ import annotations

from backend.models.article import Article


class WikipediaParser:
    """
    Converts raw Wikipedia API responses into Article objects.
    """

    @staticmethod
    def parse(response: dict) -> Article:
        """
        Parse a Wikipedia API response.

        Parameters
        ----------
        response : dict
            Raw JSON returned by Wikipedia API.

        Returns
        -------
        Article
        """

        pages = response["query"]["pages"]

        page = next(iter(pages.values()))

        if "missing" in page:
            raise ValueError("Wikipedia article not found.")

        page_id = page["pageid"]

        title = page["title"]

        url = page.get("fullurl", "")

        text = page.get("extract", "").strip()

        summary = ""

        if text:
            summary = text.split("\n")[0]

        categories = [
            category["title"].replace("Category:", "")
            for category in page.get("categories", [])
        ]

        links = [
            link["title"]
            for link in page.get("links", [])
        ]

        return Article(
            page_id=page_id,
            title=title,
            url=url,
            summary=summary,
            text=text,
            categories=categories,
            links=links,
        )