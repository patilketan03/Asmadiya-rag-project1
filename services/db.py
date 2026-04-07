from services.vector_store import VectorStore
import os
from dotenv import load_dotenv

# 🔥 Load env variables
load_dotenv()

vector_store = VectorStore(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY"),
    collection_name="rag_collection",
    dim=384
)