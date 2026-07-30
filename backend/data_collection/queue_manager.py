from __future__ import annotations

from collections import deque
from typing import Iterable


class QueueManager:
    def __init__(self):
        self._queue = deque()

    def enqueue(self, item: str):
        self._queue.append(item)

    def enqueue_many(self, items: Iterable[str]):
        self._queue.extend(items)

    def dequeue(self) -> str:
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self._queue.popleft()

    def peek(self) -> str:
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self._queue[0]

    def is_empty(self) -> bool:
        return len(self._queue) == 0

    def size(self) -> int:
        return len(self._queue)

    def clear(self):
        self._queue.clear()

    def to_list(self) -> list[str]:
        return list(self._queue)

    def from_list(self, items: list[str]):
        self._queue = deque(items)

    def __len__(self):
        return len(self._queue)

    def __iter__(self):
        return iter(self._queue)