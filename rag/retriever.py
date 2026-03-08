import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, ".env"))

import os
os.environ["HUGGINGFACEHUB_API_TOKEN"] = os.getenv("HF_TOKEN", "")
# ── paths ──
CHROMA_DIR = os.path.join(BASE_DIR, "rag", "chroma_db")

# ── embeddings ──
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# ── chroma client ──
client = chromadb.PersistentClient(path=CHROMA_DIR)
collection = client.get_or_create_collection(
    name="resolvex_knowledge",
    metadata={"hnsw:space": "cosine"}
)


def retrieve_policies(complaint_text: str, n_results: int = 3) -> list[str]:
    """Retrieve relevant policy chunks based on complaint text."""
    query_embedding = embeddings.embed_query(complaint_text)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where={"type": "policy"}
    )
    return results["documents"][0] if results["documents"] else []


def retrieve_faqs(query: str, n_results: int = 3) -> list[str]:
    """Retrieve relevant FAQ chunks based on user query."""
    query_embedding = embeddings.embed_query(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where={"type": "faq"}
    )
    return results["documents"][0] if results["documents"] else []
