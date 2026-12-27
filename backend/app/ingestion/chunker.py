
import json
from pathlib import Path


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = PROJECT_ROOT / "backend" / "processed" / "extracted_pages.json"
OUTPUT_FILE = PROJECT_ROOT / "backend" / "processed" / "chunks.json"

# Chunking configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


def split_text(text):
    """Split text into overlapping chunks."""
    chunks = []

    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def create_chunks():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        pages = json.load(file)

    all_chunks = []
    chunk_id = 1

    for page in pages:
        page_text = page.get("text", "")

        if not page_text.strip():
            continue

        text_chunks = split_text(page_text)

        for chunk_text in text_chunks:
            all_chunks.append({
                "chunk_id": chunk_id,
                "text": chunk_text,
                "source_file": page.get("source_file"),
                "page_number": page.get("page_number"),
                "document_code": page.get("document_code", "Unknown")
            })

            chunk_id += 1

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(all_chunks, file, indent=4, ensure_ascii=False)

    print("Chunking completed!")
    print("Total chunks:", len(all_chunks))
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    create_chunks()
