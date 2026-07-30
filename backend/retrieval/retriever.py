from .embedder import Embedder
from .vector_store import VectorStore


embedder = Embedder()

store = VectorStore()


while True:

    query = input("\nAsk: ")

    if query.lower() == "exit":
        break

    embedding = embedder.encode([query])[0]

    results = store.query(
        embedding,
        top_k=5,
    )

    print("\nTop Results\n")

    for i, doc in enumerate(results["documents"][0]):

        print("=" * 60)

        print(results["metadatas"][0][i]["title"])

        print()

        print(doc[:500])