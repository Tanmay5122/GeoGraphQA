import time


class RateLimiter:
    def __init__(self, requests_per_second: float = 1.0):

        self.interval = 1.0 / requests_per_second

        self.last_request = 0.0

    def wait(self):

        elapsed = time.time() - self.last_request

        if elapsed < self.interval:

            time.sleep(self.interval - elapsed)

        self.last_request = time.time()