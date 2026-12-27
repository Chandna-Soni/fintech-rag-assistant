import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import types


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = PROJECT_ROOT / "backend" / "chroma_db"

COLLECTION_NAME = "fintech_knowledge_base_gemini"
MODEL_NAME = "gemini-embedding-001"

load_dotenv(PROJECT_ROOT / "backend" / ".env", override=True)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found")

client = genai.Client(api_key=api_key)

chroma_client = chromadb.PersistentClient(path=str(DB_PATH))

collection = chroma_client.get_collection(
    name=COLLECTION_NAME
)


def retrieve_documents(question, top_k=8):
    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=768
        )
    )

    question_embedding = response.embeddings[0].values

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count())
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