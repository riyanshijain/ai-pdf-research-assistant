from fastapi import APIRouter
from pydantic import BaseModel
from app.services.rag_service import ask

router = APIRouter()


class ChatRequest(BaseModel):
    question: str
    doc_name: str


@router.post("/chat")
def chat(request: ChatRequest):
    answer = ask(request.question, request.doc_name)
    return {"answer": answer}