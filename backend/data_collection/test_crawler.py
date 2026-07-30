from backend.config.logging_config import setup_logging
from backend.data_collection.crawler import WikipediaCrawler

setup_logging()

crawler = WikipediaCrawler()

crawler.crawl(
    seed="India",
    max_articles=25,
    save_every=5,
)