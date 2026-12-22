from pymilvus import MilvusClient


class VectorStore:
    def __init__(self, uri: str, token: str, collection: str, dimension: int = 1024):
        self.client = MilvusClient(uri=uri, token=token)
        self.collection = collection
        self.dimension = dimension

    def ensure_collection(self) -> None:
        if self.client.has_collection(self.collection):
            return
        self.client.create_collection(
            collection_name=self.collection,
            dimension=self.dimension,
            metric_type="COSINE",
            consistency_level="Strong",
        )

    def search(self, vector: list[float], limit: int) -> list[dict]:
        self.ensure_collection()
        return self.client.search(
            collection_name=self.collection,
            data=[vector],
            limit=limit,
            output_fields=["text", "source"],
        )[0]
