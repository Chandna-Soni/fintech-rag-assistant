
import json
from pathlib import Path
import chromadb


PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = PROJECT_ROOT / "backend" / "processed" / "embedded_chunks.json"
DB_PATH = PROJECT_ROOT / "backend" / "chroma_db"

COLLECTION_NAME = "fintech_knowledge_base_gemini"


def store_embeddings():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Embeddings file not found: {INPUT_FILE}")

    client = chromadb.PersistentClient(path=str(DB_PATH))

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    # Avoid reloading all embeddings on every server restart.
    if collection.count() > 0:
        print("Existing ChromaDB collection found.")
        print("Total stored chunks:", collection.count())
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    batch_size = 100

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]

        collection.upsert(
            ids=[str(chunk["chunk_id"]) for chunk in batch],
            documents=[chunk["text"] for chunk in batch],
            embeddings=[chunk["embedding"] for chunk in batch],
            metadatas=[
                {
                    "source_file": chunk["source_file"] or "Unknown",
                    "page_number": chunk["page_number"] or 0,
                    "document_code": chunk["document_code"] or "Unknown"
                }
                for chunk in batch
            ]
        )

    print("ChromaDB storage completed!")
    print("Total stored chunks:", collection.count())


if __name__ == "__main__":
    store_embeddings()
