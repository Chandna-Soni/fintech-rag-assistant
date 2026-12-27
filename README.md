## Live Demo

Frontend: https://fintech-rag-assistant.vercel.app

Backend API: https://fintech-rag-backend.onrender.com

API Documentation: https://fintech-rag-backend.onrender.com/docs
# FinTech RAG Customer Support Assistant

An AI-powered customer support application that answers FinTech questions using information retrieved from policy and support documents.

The project uses Retrieval-Augmented Generation (RAG) to generate context-based answers with source references. It is designed to avoid unsupported answers when information is unavailable in the knowledge base.

## Features

- PDF text extraction and preprocessing
- Text chunking with overlapping content
- Semantic embeddings using Sentence Transformers
- Vector storage and similarity search using ChromaDB
- Context-grounded answer generation using Google Gemini
- Source references with document names and page numbers
- Fallback responses for unsupported questions
- Angular chat interface
- FastAPI REST API
- Retrieval evaluation using test questions

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Angular, TypeScript, HTML, CSS |
| Backend | Python, FastAPI |
| LLM | Google Gemini 3.5 Flash Lite |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| PDF Processing | PyMuPDF |
| API Documentation | Swagger UI |

## Architecture

1. PDF documents are loaded and text is extracted.
2. Extracted text is divided into overlapping chunks.
3. Sentence Transformers generates 384-dimensional embeddings.
4. Embeddings and document metadata are stored in ChromaDB.
5. A user question is converted into an embedding.
6. ChromaDB retrieves the eight most relevant chunks.
7. Retrieved context is passed to Google Gemini.
8. The generated answer and source references are returned to Angular.

## Knowledge Base

The application uses six sample FinBase documents:

1. Fixed Deposits and Wealth Products
2. Payments, UPI and Refund Settlement
3. Credit Cards Handbook
4. Digital Savings Accounts
5. Personal Loans Policy
6. KYC, Compliance and Security

The knowledge base contains approximately 152 pages.

## Project Structure

```text
fintech-rag-assistant/
├── backend/
│   ├── app/
│   │   ├── ingestion/
│   │   ├── embeddings/
│   │   ├── vectorstore/
│   │   ├── retrieval/
│   │   ├── generation/
│   │   ├── api/
│   │   └── evaluation/
│   ├── data/
│   ├── processed/
│   ├── chroma_db/
│   └── .env.example
├── frontend/
│   └── src/
├── requirements.txt
├── README.md
└── .gitignore
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd fintech-rag-assistant
```

### 2. Create and activate a virtual environment

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create `backend/.env` and add:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never commit your actual API key.

### 5. Prepare the knowledge base

Run these commands from the project root:

```bash
python -m backend.app.ingestion.pdf_loader
python -m backend.app.ingestion.chunker
python -m backend.app.embeddings.embedder
python -m backend.app.vectorstore.store
```

### 6. Start the backend

```bash
python -m uvicorn backend.app.api.main:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/health

### 7. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm start
```

Frontend: http://localhost:4200

## API Reference

### POST /ask

Accepts a customer question and returns an answer with source references.

Example request:

```json
{
  "question": "My UPI transaction failed but money was deducted. When will I get my refund?"
}
```

Example response structure:

```json
{
  "question": "My UPI transaction failed but money was deducted. When will I get my refund?",
  "answer": "Answer generated using retrieved policy context...",
  "sources": [
    {
      "source_id": 1,
      "file": "sample_2.pdf",
      "page": 4
    }
  ]
}
```

### GET /health

Checks whether the backend API is running.

## Evaluation

The retrieval evaluation uses seven answerable questions and two unanswerable questions.

| Metric | Result |
|---|---:|
| Answerable test questions | 7 |
| Expected documents retrieved in top 8 | 7/7 |
| Retrieval Hit@8 | 100% |
| Unanswerable questions | 2 |
| Unanswerable questions receiving fallback | 2/2 |

**Note:** Hit@8 measures whether the expected document appears among the eight retrieved results. It does not independently measure answer correctness, citation precision, or groundedness.

Run evaluation:

```bash
python -m backend.app.evaluation.evaluate
```

## Grounding and Limitations

- Answers are generated using retrieved knowledge-base context.
- The generation prompt instructs Gemini not to invent unsupported information.
- The assistant is instructed to acknowledge when information is unavailable.
- Source references identify retrieved documents and page numbers.
- The knowledge base is limited to the six supplied sample documents.
- Further evaluation is required to measure answer correctness, citation accuracy, and groundedness.
- Gemini API access and an internet connection are required for answer generation.

## Future Improvements

- Hybrid keyword and semantic search
- Cross-encoder reranking
- Conversation memory
- Streaming responses
- Automated groundedness and citation evaluation
- Docker deployment
- Retrieval confidence scoring

## License

Developed as an educational assessment project.