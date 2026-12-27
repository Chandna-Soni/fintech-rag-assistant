import json
from pathlib import Path
from sentence_transformers import SentenceTransformer


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = PROJECT_ROOT / "backend" / "processed" / "chunks.json"

OUTPUT_FILE = PROJECT_ROOT / "backend" / "processed" / "embedded_chunks.json"


# Embedding model
MODEL_NAME = "all-MiniLM-L6-v2"


def generate_embeddings():
    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    texts = [chunk["text"] for chunk in chunks]

    print("Generating embeddings for", len(texts), "chunks...")

    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding.tolist()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False)

    print("\nEmbedding generation completed!")
    print("Total embedded chunks:", len(chunks))
    print("Embedding dimensions:", len(embeddings[0]))
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_embeddings()
