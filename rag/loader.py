import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
import chromadb
from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, ".env"))

import os
os.environ["HUGGINGFACEHUB_API_TOKEN"] = os.getenv("HF_TOKEN", "")
# ── paths ──
POLICIES_DIR = os.path.join(BASE_DIR, "rag", "policies")
FAQS_DIR     = os.path.join(BASE_DIR, "rag", "faqs")
CHROMA_DIR   = os.path.join(BASE_DIR, "rag", "chroma_db")

# ── embeddings ──
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# ── chroma client ──
client = chromadb.PersistentClient(path=CHROMA_DIR)

# ── collection ──
collection = client.get_or_create_collection(
    name="resolvex_knowledge",
    metadata={"hnsw:space": "cosine"}
)


def load_files_from_dir(directory: str) -> list[dict]:
    """Load all .txt files from a directory."""
    docs = []
    if not os.path.exists(directory):
        print(f"⚠️ Directory not found: {directory}")
        return docs
    for filename in os.listdir(directory):
        if filename.endswith(".txt"):
            filepath = os.path.join(directory, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            docs.append({
                "content": content,
                "filename": filename,
                "type": "policy" if "policy" in filename else "faq"
            })
            print(f"📄 Loaded: {filename}")
    return docs


def chunk_documents(docs: list[dict]) -> tuple[list[str], list[dict], list[str]]:
    """Chunk documents into smaller pieces."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=50
    )

    all_texts     = []
    all_metadatas = []
    all_ids       = []

    for doc in docs:
        chunks = splitter.split_text(doc["content"])
        for i, chunk in enumerate(chunks):
            all_texts.append(chunk)
            all_metadatas.append({
                "filename":    doc["filename"],
                "type":        doc["type"],
                "chunk_index": i
            })
            all_ids.append(f"{doc['filename']}_{i}")

    return all_texts, all_metadatas, all_ids


def embed_and_store(texts: list[str], metadatas: list[dict], ids: list[str]):
    """Embed texts and store in ChromaDB."""
    print(f"\n🔄 Embedding {len(texts)} chunks...")

    batch_size = 50
    for i in range(0, len(texts), batch_size):
        batch_texts     = texts[i:i + batch_size]
        batch_metadatas = metadatas[i:i + batch_size]
        batch_ids       = ids[i:i + batch_size]

        batch_embeddings = embeddings.embed_documents(batch_texts)

        collection.upsert(
            documents=batch_texts,
            embeddings=batch_embeddings,
            metadatas=batch_metadatas,
            ids=batch_ids
        )
        print(f"✅ Stored batch {i // batch_size + 1} ({len(batch_texts)} chunks)")


def load_all():
    """Load all policies and FAQs into ChromaDB."""
    print("━" * 50)
    print("  ResolveX Knowledge Base Loader")
    print("━" * 50)

    print("\n📂 Loading policies...")
    policy_docs = load_files_from_dir(POLICIES_DIR)

    print("\n📂 Loading FAQs...")
    faq_docs = load_files_from_dir(FAQS_DIR)

    all_docs = policy_docs + faq_docs
    print(f"\n📚 Total files loaded: {len(all_docs)}")

    if not all_docs:
        print("❌ No documents found!")
        return

    texts, metadatas, ids = chunk_documents(all_docs)
    print(f"✂️  Total chunks: {len(texts)}")

    embed_and_store(texts, metadatas, ids)

    print("\n━" * 50)
    print(f"  ✅ Knowledge base loaded successfully!")
    print(f"  📊 Total chunks stored: {len(texts)}")
    print(f"  📁 Policies: {len(policy_docs)} files")
    print(f"  📁 FAQs: {len(faq_docs)} files")
    print("━" * 50)


if __name__ == "__main__":
    load_all()
