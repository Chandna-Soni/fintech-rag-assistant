
import fitz
import json
import re
from pathlib import Path


# Locate project folders
BACKEND_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BACKEND_DIR / "data"
OUTPUT_DIR = BACKEND_DIR / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def clean_text(text):
    """Remove unnecessary spaces while preserving paragraph breaks."""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdfs():
    all_pages = []

    pdf_files = sorted(DATA_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in:", DATA_DIR)
        return

    for pdf_path in pdf_files:
        print(f"\nProcessing: {pdf_path.name}")

        try:
            document = fitz.open(pdf_path)
            extracted_chars = 0
            blank_pages = 0

            for page_number, page in enumerate(document, start=1):
                text = clean_text(page.get_text("text"))

                if not text:
                    blank_pages += 1
                    continue

                extracted_chars += len(text)

                all_pages.append({
                    "source_file": pdf_path.name,
                    "page_number": page_number,
                    "text": text
                })

            print("Total pages:", len(document))
            print("Extracted characters:", extracted_chars)
            print("Blank pages:", blank_pages)

            document.close()

        except Exception as error:
            print(f"Error processing {pdf_path.name}: {error}")

    output_file = OUTPUT_DIR / "extracted_pages.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(all_pages, file, ensure_ascii=False, indent=2)

    print("\nPDF extraction completed!")
    print("Total extracted pages:", len(all_pages))
    print("Saved output to:", output_file)


if __name__ == "__main__":
    extract_pdfs()
