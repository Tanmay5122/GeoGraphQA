from __future__ import annotations

from backend.retrieval.graph_retriever import GraphRetriever
from backend.inference.pipeline import GeoGraphQA


def main():

    print("=" * 70)
    print("GeoGraphQA INTERACTIVE TEST")
    print("=" * 70)

    retriever = GraphRetriever(
        store_dir="datasets/graph"
    )

    qa = GeoGraphQA(
        retriever=retriever
    )

    print("\nAvailable graph files:")

    if retriever.store_dir.exists():

        files = list(
            retriever.store_dir.glob("*.json")
        )

        for file in files:
            print(f"- {file.name}")

    else:
        print("No graph directory found.")

    print("\n" + "=" * 70)
    print("Ask questions continuously.")
    print("Type 'exit' or 'quit' to stop.")
    print("=" * 70)

    try:

        while True:

            print()

            question = input(
                "You: "
            ).strip()

            # --------------------------------------------------
            # EXIT
            # --------------------------------------------------

            if question.lower() in {
                "exit",
                "quit",
                "q",
            }:

                print(
                    "\nExiting GeoGraphQA..."
                )

                break

            # --------------------------------------------------
            # EMPTY INPUT
            # --------------------------------------------------

            if not question:

                print(
                    "Please enter a question."
                )

                continue

            # --------------------------------------------------
            # ASK QA SYSTEM
            # --------------------------------------------------

            try:

                results = qa.ask(
                    question,
                    top_k=5,
                )

            except Exception as exc:

                print(
                    f"\nError: {exc}"
                )

                continue

            # --------------------------------------------------
            # NO RESULTS
            # --------------------------------------------------

            if not results:

                print(
                    "\nGeoGraphQA: "
                    "I could not find relevant "
                    "information."
                )

                continue

            # --------------------------------------------------
            # BEST RESULT
            # --------------------------------------------------

            best = results[0]

            print(
                "\nGeoGraphQA:"
            )

            print(
                best["answer"]
            )

            print(
                f"\nConfidence: "
                f"{best['confidence']:.2f}"
            )

            print(
                f"Retrieval score: "
                f"{best['retrieval_score']:.2f}"
            )

            print(
                f"Final score: "
                f"{best['final_score']:.2f}"
            )

            print(
                f"Source: "
                f"{best['title']}"
            )

    finally:

        retriever.close()

    print("\n" + "=" * 70)
    print("GeoGraphQA stopped.")
    print("=" * 70)


if __name__ == "__main__":
    main()