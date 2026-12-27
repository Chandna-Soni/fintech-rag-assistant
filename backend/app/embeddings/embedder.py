
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ClientError


PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = PROJECT_ROOT / "backend" / "processed" / "chunks.json"
OUTPUT_FILE = PROJECT_ROOT / "backend" / "processed" / "embedded_chunks.json"
CHECKPOINT_FILE = PROJECT_ROOT / "backend" / "processed" / "gemini_embedding_progress.json"

MODEL_NAME = "gemini-embedding-001"
BATCH_SIZE = 10


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False)


def generate_embeddings():
    load_dotenv(PROJECT_ROOT / "backend" / ".env", override=True)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found")

    client = genai.Client(api_key=api_key)

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    # Resume from the last saved checkpoint.
    if CHECKPOINT_FILE.exists():
        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as file:
            saved_chunks = json.load(file)

        if (
            len(saved_chunks) == len(chunks)
            and all(
                len(c.get("embedding", [])) == 768
                for c in saved_chunks
            )
        ):
            chunks = saved_chunks
            print("Resuming saved embedding progress...")
        else:
            print("Old checkpoint is incomplete or incompatible.")
            for chunk in chunks:
                chunk.pop("embedding", None)

    else:
        for chunk in chunks:
            chunk.pop("embedding", None)

    completed = sum(
        1 for chunk in chunks
        if len(chunk.get("embedding", [])) == 768
    )

    print("Total chunks:", len(chunks))
    print("Already completed:", completed)

    # Wait for the previous rate-limit window to clear.
    if completed == 0:
        print("Waiting 65 seconds for quota reset...")
        time.sleep(65)

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]

        if all(len(c.get("embedding", [])) == 768 for c in batch):
            continue

        texts = [c["text"] for c in batch]

        while True:
            try:
                response = client.models.embed_content(
                    model=MODEL_NAME,
                    contents=texts,
                    config=types.EmbedContentConfig(
                        task_type="RETRIEVAL_DOCUMENT",
                        output_dimensionality=768
                    )
                )
                break

            except ClientError as error:
                if error.code == 429:
                    print("Rate limit reached. Waiting 65 seconds...")
                    time.sleep(65)
                else:
                    raise

        for chunk, item in zip(batch, response.embeddings):
            chunk["embedding"] = item.values

        # Save after every batch.
        save_json(CHECKPOINT_FILE, chunks)

        completed = sum(
            1 for c in chunks
            if len(c.get("embedding", [])) == 768
        )

        print(f"Completed {completed} / {len(chunks)}")

        # Stay below the free-tier per-minute quota.
        if completed % 90 == 0 and completed < len(chunks):
            print("Pausing 65 seconds to respect Gemini quota...")
            time.sleep(65)

    save_json(OUTPUT_FILE, chunks)

    print("\nAll embeddings generated successfully!")
    print("Total embedded chunks:", len(chunks))
    print("Dimensions:", len(chunks[0]["embedding"]))
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_embeddings()
