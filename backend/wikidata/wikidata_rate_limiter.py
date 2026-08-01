from __future__ import annotations

import random
import time
from threading import Lock


class WikidataRateLimiter:
    """
    Thread-safe rate limiter for Wikidata requests.
    """

    def __init__(
        self,
        requests_per_second: float = 0.5,
    ) -> None:

        if requests_per_second <= 0:
            raise ValueError(
                "requests_per_second must be greater than 0"
            )

        self.interval = 1.0 / requests_per_second

        self.last_request = 0.0

        self.lock = Lock()

    def wait(self) -> None:

        with self.lock:

            elapsed = time.monotonic() - self.last_request

            remaining = self.interval - elapsed

            if remaining > 0:
                time.sleep(remaining)

            self.last_request = time.monotonic()

    @staticmethod
    def backoff(
        attempt: int,
        base_delay: float = 2.0,
    ) -> None:

        delay = base_delay * (2 ** attempt)

        jitter = random.uniform(0, 1)

        time.sleep(delay + jitter)