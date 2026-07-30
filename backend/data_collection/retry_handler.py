import time
import logging

logger = logging.getLogger(__name__)


class RetryHandler:

    def __init__(self, attempts=3, delay=2):

        self.attempts = attempts

        self.delay = delay

    def execute(self, func, *args, **kwargs):

        last_exception = None

        for attempt in range(1, self.attempts + 1):

            try:

                return func(*args, **kwargs)

            except Exception as e:

                last_exception = e

                logger.warning(
                    "Attempt %d/%d failed: %s",
                    attempt,
                    self.attempts,
                    e,
                )

                if attempt < self.attempts:

                    time.sleep(self.delay)

        raise last_exception