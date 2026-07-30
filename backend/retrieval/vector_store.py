from pathlib import Path

import chromadb
from chromadb.config import Settings


class VectorStore:

    def __init__(self):

        db_path = Path("chromadb")

        self.client = chromadb.PersistentClient(
            path=str(db_path),
            settings=Settings(anonymized_telemetry=False)
        )

        self.collection = self.client.get_or_create_collection(
            name="geographqa"
        )

    def add(
        self,
        ids,
        documents,
        embeddings,
        metadatas,
    ):

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas,
        )

    def query(
        self,
        embedding,
        top_k=5,
    ):

        return self.collection.query(
            query_embeddings=[embedding.tolist()],
            n_results=top_k,
        )