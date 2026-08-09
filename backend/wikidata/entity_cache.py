from __future__ import annotations

"""
Persistent Wikidata Entity Cache.

Stores complete Wikidata entity JSON on disk so repeated runs do
not repeatedly call the Wikidata API.
"""

import json
from pathlib import Path
from typing import Any


class EntityCache:
    def __init__(
        self,
        cache_dir: str | Path = "datasets/wikidata/entities",
    ) -> None:
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, wikidata_id: str) -> Path:
        return self.cache_dir / f"{wikidata_id}.json"

    def exists(self, wikidata_id: str) -> bool:
        return self._path(wikidata_id).exists()

    def get(self, wikidata_id: str) -> dict[str, Any] | None:
        path = self._path(wikidata_id)
        if not path.exists():
            return None

        try:
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            return None

    def put(
        self,
        wikidata_id: str,
        entity: dict[str, Any],
    ) -> None:
        path = self._path(wikidata_id)
        tmp = path.with_suffix(".tmp")

        with tmp.open("w", encoding="utf-8") as f:
            json.dump(
                entity,
                f,
                indent=2,
                ensure_ascii=False,
            )

        tmp.replace(path)

    def remove(self, wikidata_id: str) -> bool:
        path = self._path(wikidata_id)
        if not path.exists():
            return False
        path.unlink()
        return True

    def clear(self) -> None:
        for file in self.cache_dir.glob("*.json"):
            file.unlink()

    def list_ids(self) -> list[str]:
        return sorted(p.stem for p in self.cache_dir.glob("*.json"))

    def stats(self) -> dict[str, int]:
        files = list(self.cache_dir.glob("*.json"))
        return {
            "entities": len(files),
            "storage_bytes": sum(f.stat().st_size for f in files),
        }

    def __contains__(self, wikidata_id: str) -> bool:
        return self.exists(wikidata_id)

    def __len__(self) -> int:
        return len(self.list_ids())