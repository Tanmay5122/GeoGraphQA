from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "datasets" / "raw" / "articles"

TOPICS_FILE = BASE_DIR / "backend" / "data_collection" / "topics.txt"

LOG_FILE = BASE_DIR / "datasets" / "raw" / "crawl_log.json"

MAX_DEPTH = 2

MAX_LINKS_PER_PAGE = 20

REQUEST_DELAY = 1.0

USER_AGENT = (
    "GeoGraphQABot/1.0 "
    "(Educational Research Project)"
)