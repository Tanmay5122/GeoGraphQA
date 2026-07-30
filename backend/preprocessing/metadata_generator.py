from datetime import datetime


class MetadataGenerator:

    @staticmethod
    def create(
        article,
        chunk_id: int,
        text: str,
    ):

        return {

            "chunk_id": f"CHUNK_{chunk_id:07d}",

            "article_id": article["id"],

            "title": article["title"],

            "source": article["source"],

            "url": article["url"],

            "retrieved_at": article["retrieved_at"],

            "created_at": datetime.utcnow().isoformat(),

            "text": text,
        }