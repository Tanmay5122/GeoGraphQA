"""
Global project configuration.

This module centralizes all important filesystem paths used
throughout the GeoGraphQA project.

Author: GeoGraphQA
"""

from pathlib import Path

# ------------------------------------------------------------------
# Project Root
# ------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# ------------------------------------------------------------------
# Dataset Directories
# ------------------------------------------------------------------

DATASETS_DIR = PROJECT_ROOT / "datasets"

RAW_DATA_DIR = DATASETS_DIR / "raw"
PROCESSED_DATA_DIR = DATASETS_DIR / "processed"
QA_DATA_DIR = DATASETS_DIR / "qa"

# ------------------------------------------------------------------
# Models
# ------------------------------------------------------------------

MODELS_DIR = PROJECT_ROOT / "models"

# ------------------------------------------------------------------
# Vector Database
# ------------------------------------------------------------------

CHROMA_DIR = PROJECT_ROOT / "chromadb"

# ------------------------------------------------------------------
# Logs
# ------------------------------------------------------------------

LOG_DIR = PROJECT_ROOT / "logs"

# ------------------------------------------------------------------
# Ensure Required Directories Exist
# ------------------------------------------------------------------

REQUIRED_DIRS = [
    DATASETS_DIR,
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    QA_DATA_DIR,
    MODELS_DIR,
    CHROMA_DIR,
    LOG_DIR,
]

for directory in REQUIRED_DIRS:
    directory.mkdir(parents=True, exist_ok=True)

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_DIR = BASE_DIR / "datasets"

RAW_DATA_DIR = DATASET_DIR / "raw"

PROCESSED_DATA_DIR = DATASET_DIR / "processed"

CHUNKS_DATA_DIR = DATASET_DIR / "chunks"

METADATA_DIR = DATASET_DIR / "metadata"

CRAWL_DATA_DIR = DATASET_DIR / "crawl"

LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)
ENTITY_CACHE_DIR = DATASET_DIR / "entity_cache"

ENTITY_CACHE_DIR.mkdir(
    parents=True,
    exist_ok=True,
)