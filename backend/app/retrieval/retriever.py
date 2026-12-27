
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = PROJECT_ROOT / "backend" / "chroma_db"

COLLECTION_NAME = "fintech_knowledge_base"
MODEL_NAME = "all-MiniLM-L6-v2"

# Load existing database and embedding model
client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_collection(
    name=COLLECTION_NAME
)

model = SentenceTransformer(MODEL_NAME)


def retrieve_documents(question, top_k=8):
    question_embedding = model.encode(
        question,
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=top_k
    )

    retrieved_documents = []

    for i in range(len(results["documents"][0])):
        retrieved_documents.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return retrieved_documents


if __name__ == "__main__":
    question = "What is the refund timeline for UPI transactions?"

    results = retrieve_documents(question)

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Source:", result["metadata"]["source_file"])
        print("Page:", result["metadata"]["page_number"])
        print("Distance:", result["distance"])
        print("Text:", result["text"][:300])
