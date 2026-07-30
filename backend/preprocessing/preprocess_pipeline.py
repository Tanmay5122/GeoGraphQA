import json
from pathlib import Path

from cleaner import TextCleaner
from chunker import TextChunker
from metadata_generator import MetadataGenerator


BASE = Path(__file__).resolve().parents[2]

RAW_DIR = BASE / "datasets" / "raw" / "articles"

OUTPUT = BASE / "datasets" / "processed"

OUTPUT.mkdir(exist_ok=True)

CORPUS = OUTPUT / "corpus.jsonl"


cleaner = TextCleaner()

chunker = TextChunker(
    chunk_size=300,
    overlap=50
)

chunk_counter = 1

with open(
    CORPUS,
    "w",
    encoding="utf-8"
) as writer:

    for file in RAW_DIR.glob("*.json"):

        with open(
            file,
            encoding="utf-8"
        ) as f:

            article = json.load(f)

        cleaned = cleaner.clean(article["content"])

        chunks = chunker.split(cleaned)

        for chunk in chunks:

            record = MetadataGenerator.create(
                article,
                chunk_counter,
                chunk
            )

            writer.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                )
                + "\n"
            )

            chunk_counter += 1

print(f"Generated {chunk_counter-1} chunks.")