import logging

from backend.config.settings import LOG_DIR


def setup_logging():

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(
                LOG_DIR / "crawler.log",
                encoding="utf-8",
            ),
            logging.StreamHandler(),
        ],
    )