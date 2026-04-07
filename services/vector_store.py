from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
import uuid


class VectorStore:
    def __init__(self, url: str, api_key: str, collection_name: str, dim: int):
        self.client = QdrantClient(url=url, api_key=api_key, timeout=60)
        self.collection_name = collection_name

        # 🔥 CHECK if collection exists
        collections = self.client.get_collections().collections
        collection_names = [c.name for c in collections]

        if self.collection_name not in collection_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
            )

    def add_embeddings(self, embeddings, chunks):
        points = []

        for vector, chunk in zip(embeddings, chunks):
            points.append(
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vector.tolist(),
                    payload={"text": chunk}
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

    def query(self, query_vector, top_k=2):
        results = self.client.query_points(
            collection_name=self.collection_name,
              query=query_vector.tolist(),
            limit=top_k
        )

        return [point.payload["text"] for point in results.points]