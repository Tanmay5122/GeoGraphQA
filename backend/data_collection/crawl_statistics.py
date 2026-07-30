from dataclasses import dataclass


@dataclass
class CrawlStatistics:

    visited: int = 0

    saved: int = 0

    failed: int = 0

    queued: int = 0

    duplicates: int = 0

    start_time: float = 0.0

    def summary(self):

        return {
            "visited": self.visited,
            "saved": self.saved,
            "failed": self.failed,
            "queued": self.queued,
            "duplicates": self.duplicates,
        }