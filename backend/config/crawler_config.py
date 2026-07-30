from dataclasses import dataclass


@dataclass(frozen=True)
class CrawlerConfig:
    # Crawl
    seed: str = "India"
    max_articles: int = 1000
    max_depth: int = 3

    # Persistence
    save_every: int = 20

    # HTTP
    request_timeout: int = 30

    # Retry
    retry_attempts: int = 3
    retry_delay: float = 2.0

    # Rate limiting
    requests_per_second: float = 1.0

    # Logging
    show_progress: bool = True