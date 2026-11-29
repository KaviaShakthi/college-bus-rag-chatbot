
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.service.ingestion_service import ingest_csv
from app.rag.rag import get_bus_answer
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="College Bus Chatbot")


class ChatRequest(BaseModel):
    question: str


@app.post("/ingest")
def ingest_data() -> dict:
    try:
        ingested_count = ingest_csv()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "status": "success",
        "documents_ingested": ingested_count,
    }


@app.post("/chat")
def chat(request: ChatRequest) -> dict:
    try:
        result = get_bus_answer(request.question)
        return result
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Chatbot error: {str(exc)}",
        ) from exc

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)