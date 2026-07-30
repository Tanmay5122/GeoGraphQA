import json
from pathlib import Path

from tqdm import tqdm

from embedder import Embedder
from vector_store import VectorStore


BASE = Path(__file__).resolve().parents[2]

CORPUS = BASE / "datasets" / "processed" / "corpus.jsonl"


embedder = Embedder()

store = VectorStore()


ids = []
documents = []
metadatas = []

with open(CORPUS, encoding="utf-8") as f:

    for line in tqdm(f):

        item = json.loads(line)

        ids.append(item["chunk_id"])

        documents.append(item["text"])

        metadatas.append({

            "title": item["title"],

            "source": item["source"],

            "url": item["url"],

            "article_id": item["article_id"]

        })

print("Generating embeddings...")

embeddings = embedder.encode(documents)

print("Saving to ChromaDB...")

store.add(
    ids,
    documents,
    embeddings,
    metadatas,
)

print("Done.")