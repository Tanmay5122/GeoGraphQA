class GeoGraphQA:

    def __init__(self, retriever, qa_model):

        self.retriever = retriever
        self.qa = qa_model

    def ask(self, question, top_k=5):

        docs = self.retriever.search(question, k=top_k)

        candidates = []

        for doc in docs:

            answer, qa_conf = self.qa.predict(
                question,
                doc["text"],
            )

            retrieval_score = float(doc.get("score", 0.0))

            final_score = (
                0.6 * retrieval_score +
                0.4 * qa_conf
            )

            candidates.append({

                "answer": answer,

                "confidence": qa_conf,

                "retrieval_score": retrieval_score,

                "final_score": final_score,

                "title": doc["title"],

                "context": doc["text"]

            })

        candidates.sort(
            key=lambda x: x["final_score"],
            reverse=True
        )

        return candidates