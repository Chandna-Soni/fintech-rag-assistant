
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.retrieval.retriever import retrieve_documents
from backend.app.generation.generator import generate_answer


app = FastAPI(
    title="FinTech RAG Customer Support API",
    description="AI-powered customer support using financial policy documents",
    version="1.0.0"
)

allowed_origins = os.getenv(
    "FRONTEND_ORIGIN",
    "http://localhost:4200"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "FinTech RAG API is running"
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        question = request.question.strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )

        documents = retrieve_documents(question, top_k=8)
        result = generate_answer(question, documents)

        return {
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(error)}"
        )
