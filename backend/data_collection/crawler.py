from __future__ import annotations

import logging

from backend.data_collection.wikipedia_client import WikipediaClient
from backend.data_collection.parser import WikipediaParser
from backend.data_collection.queue_manager import QueueManager
from backend.data_collection.link_filter import LinkFilter
from backend.data_collection.storage.article_storage import ArticleStorage
from backend.data_collection.storage.state_storage import StateStorage

logger = logging.getLogger(__name__)


class WikipediaCrawler:

    def __init__(self):

        self.client = WikipediaClient()
        self.storage = ArticleStorage()
        self.state = StateStorage()

        self.queue = QueueManager()
        self.visited = self.state.load_visited()

        self.queue.from_list(self.state.load_queue())

    def crawl(
        self,
        seed: str,
        max_articles: int = 100,
        save_every: int = 10,
    ):

        if self.queue.is_empty():
            self.queue.enqueue(seed)

        crawled = 0

        while (
            not self.queue.is_empty()
            and crawled < max_articles
        ):

            title = self.queue.dequeue()

            if title in self.visited:
                continue

            logger.info("Crawling: %s", title)

            try:

                response = self.client.get_article(title)

                article = WikipediaParser.parse(response)

                self.storage.save(article)

            except Exception as e:

                logger.exception("Failed: %s", title)

                continue

            self.visited.add(article.title)

            links = LinkFilter.filter(article.links)

            for link in links:

                if link not in self.visited:

                    self.queue.enqueue(link)

            crawled += 1

            if crawled % save_every == 0:

                self._save_state(crawled)

        self._save_state(crawled)

        logger.info(
            "Finished. Crawled %d articles.",
            crawled,
        )

    def _save_state(self, crawled: int):

        self.state.save_queue(
            self.queue.to_list()
        )

        self.state.save_visited(
            self.visited
        )

        self.state.save_checkpoint(
            {
                "visited": len(self.visited),
                "queue_size": self.queue.size(),
                "articles_saved": crawled,
            }
        )