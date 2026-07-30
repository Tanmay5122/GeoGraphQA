from __future__ import annotations

import json
from pathlib import Path

from backend.config.settings import CRAWL_DATA_DIR


class StateStorage:
    def __init__(self, storage_dir: Path | None = None):

        self.storage_dir = storage_dir or CRAWL_DATA_DIR

        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.queue_file = self.storage_dir / "queue.json"
        self.visited_file = self.storage_dir / "visited.json"
        self.checkpoint_file = self.storage_dir / "checkpoint.json"

    def save_queue(self, queue: list[str]):
        with open(self.queue_file, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2, ensure_ascii=False)

    def load_queue(self) -> list[str]:
        if not self.queue_file.exists():
            return []
        with open(self.queue_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_visited(self, visited: set[str]):
        with open(self.visited_file, "w", encoding="utf-8") as f:
            json.dump(sorted(list(visited)), f, indent=2, ensure_ascii=False)

    def load_visited(self) -> set[str]:
        if not self.visited_file.exists():
            return set()
        with open(self.visited_file, "r", encoding="utf-8") as f:
            return set(json.load(f))

    def save_checkpoint(self, checkpoint: dict):
        with open(self.checkpoint_file, "w", encoding="utf-8") as f:
            json.dump(checkpoint, f, indent=2, ensure_ascii=False)

    def load_checkpoint(self) -> dict:
        if not self.checkpoint_file.exists():
            return {}
        with open(self.checkpoint_file, "r", encoding="utf-8") as f:
            return json.load(f)