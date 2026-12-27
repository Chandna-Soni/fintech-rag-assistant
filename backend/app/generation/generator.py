
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load API key from backend/.env
PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / "backend" / ".env"

load_dotenv(ENV_FILE, override=True)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in backend/.env")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"

ABSTAIN_MESSAGE = (
    "I couldn't find this information in the available documents. "
    "Please contact customer support for assistance."
)


def generate_answer(question, retrieved_documents):

    if not retrieved_documents:
        return {
            "answer": ABSTAIN_MESSAGE,
            "sources": []
        }

    context_parts = []
    sources = []

    for index, document in enumerate(retrieved_documents, start=1):
        metadata = document["metadata"]

        source = {
            "source_id": index,
            "file": metadata["source_file"],
            "page": metadata["page_number"]
        }

        sources.append(source)

        context_parts.append(
            f"[Source {index}]\n"
            f"File: {source['file']}\n"
            f"Page: {source['page']}\n"
            f"Content:\n{document['text']}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are FinBase's professional FinTech customer support assistant.

Your task is to answer customer questions accurately using ONLY
the retrieved document context provided below.

STRICT GROUNDING RULES:

1. Use only facts explicitly supported by the retrieved context.
2. Never use outside knowledge or make assumptions.
3. Never invent interest rates, amounts, eligibility criteria,
   policies, timelines, or procedures.
4. If the context does not contain enough information to answer,
   respond with exactly:
   "{ABSTAIN_MESSAGE}"
5. If only part of the question can be answered, provide the
   supported information and clearly mention what is unavailable.
6. Do not contradict yourself or append an unnecessary refusal
   after providing a complete answer.
7. Do not treat a policy exclusion as missing information.
   If the documents explicitly state that a service is unavailable,
   communicate that clearly.

CITATION RULES:

1. Cite every factual claim using the relevant source label,
   such as [Source 1].
2. Cite ONLY sources that directly support that specific claim.
3. Never cite all sources automatically.
4. Do not invent source numbers.
5. If a claim is supported by multiple sources, cite the relevant ones.

ANSWER STYLE:

1. Be professional, polite, and concise.
2. Use simple language that customers can understand.
3. Use bullet points when explaining multiple features or requirements.
4. Include exact figures and timelines only when clearly available
   in the retrieved context.
5. Do not add a separate conclusion saying information is unavailable
   when you have already answered the question.

CUSTOMER QUESTION:
{question}

RETRIEVED DOCUMENT CONTEXT:
{context}

Provide the final customer-facing answer:
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        answer = response.text.strip() if response.text else ABSTAIN_MESSAGE

    except Exception as error:
        print(f"Gemini generation error: {error}")
        answer = (
            "I'm unable to generate a response right now. "
            "Please try again later."
        )

    return {
        "answer": answer,
        "sources": sources
    }


if __name__ == "__main__":
    from backend.app.retrieval.retriever import retrieve_documents

    question = (
        "My UPI transaction failed but money was deducted. "
        "When will I get my refund?"
    )

    documents = retrieve_documents(question)

    result = generate_answer(question, documents)

    print("\nCUSTOMER QUESTION:")
    print(question)

    print("\nGENERATED ANSWER:")
    print(result["answer"])

    print("\nSOURCES:")

    for source in result["sources"]:
        print(
            f"[Source {source['source_id']}] "
            f"{source['file']} - Page {source['page']}"
        )