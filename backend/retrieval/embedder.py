from sentence_transformers import SentenceTransformer


class Embedder:
    """
    Wrapper around SentenceTransformer.
    """

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2"
    ):

        print(f"Loading embedding model: {model_name}")

        self.model = SentenceTransformer(model_name)

    def encode(self, texts):

        return self.model.encode(
            texts,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )