from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.config.settings import ENTITY_CACHE_DIR


class EntityCache:
    """
    Persistent cache for Wikidata entity resolution.

    Cache key format:
        entity_type::normalized_entity_name

    Example:
        country::india
        person::hindustan
        organization::hindustan
    """

    def __init__(
        self,
        cache_file: Path | None = None,
    ) -> None:

        self.cache_file = (
            cache_file
            or ENTITY_CACHE_DIR / "wikidata_cache.json"
        )

        self.cache_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self._cache = self._load()

    def _load(
        self,
    ) -> dict[str, dict[str, Any]]:

        if not self.cache_file.exists():
            return {}

        try:

            with open(
                self.cache_file,
                "r",
                encoding="utf-8",
            ) as file:

                data = json.load(file)

                if isinstance(data, dict):
                    return data

        except (
            json.JSONDecodeError,
            OSError,
        ):
            return {}

        return {}

    @staticmethod
    def _create_key(
        name: str,
        entity_type: str,
    ) -> str:

        normalized_name = (
            name.casefold().strip()
        )

        normalized_type = (
            entity_type.casefold().strip()
        )

        return (
            f"{normalized_type}"
            f"::{normalized_name}"
        )

    def get(
        self,
        name: str,
        entity_type: str,
    ) -> dict[str, Any] | None:

        key = self._create_key(
            name,
            entity_type,
        )

        return self._cache.get(key)

    def set(
        self,
        name: str,
        entity_type: str,
        data: dict[str, Any],
    ) -> None:

        key = self._create_key(
            name,
            entity_type,
        )

        self._cache[key] = data

        self._save()

    def _save(self) -> None:
        """
        Save atomically to reduce risk of corrupting
        the cache if execution stops during writing.
        """

        temporary_file = (
            self.cache_file.with_suffix(".tmp")
        )

        with open(
            temporary_file,
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                self._cache,
                file,
                ensure_ascii=False,
                indent=2,
            )

        temporary_file.replace(
            self.cache_file
        )

    def contains(
        self,
        name: str,
        entity_type: str,
    ) -> bool:

        key = self._create_key(
            name,
            entity_type,
        )

        return key in self._cache

    def size(self) -> int:

        return len(self._cache)

    def clear(self) -> None:

        self._cache.clear()

        if self.cache_file.exists():
            self.cache_file.unlink()