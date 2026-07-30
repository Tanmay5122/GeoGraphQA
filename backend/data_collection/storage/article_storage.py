
"""
Persistent storage for Wikipedia Articles.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from backend.config.settings import RAW_DATA_DIR
from backend.models.article import Article
from backend.data_collection.storage.utils import sanitize_filename

logger = logging.getLogger(__name__)


class ArticleStorage:
    """
    Handles persistence of Article objects.
    """

    def __init__(self, storage_dir: Path | None = None):

        self.storage_dir = storage_dir or RAW_DATA_DIR

        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, title: str) -> Path:

        filename = sanitize_filename(title)

        return self.storage_dir / f"{filename}.json"

    def save(self, article: Article) -> Path:

        path = self._path(article.title)

        with open(path, "w", encoding="utf-8") as f:

            json.dump(
                article.to_dict(),
                f,
                indent=2,
                ensure_ascii=False,
            )

        logger.info("Saved article: %s", article.title)

        return path

    def load(self, title: str) -> Article:

        path = self._path(title)

        if not path.exists():

            raise FileNotFoundError(title)

        with open(path, "r", encoding="utf-8") as f:

            data = json.load(f)

        return Article.from_dict(data)

    def exists(self, title: str) -> bool:

        return self._path(title).exists()

    def delete(self, title: str):

        path = self._path(title)

        if path.exists():

            path.unlink()

            logger.info("Deleted %s", title)

    def list_articles(self) -> list[str]:

        return sorted(
            p.stem
            for p in self.storage_dir.glob("*.json")
        )

    def article_count(self) -> int:

        return len(self.list_articles())