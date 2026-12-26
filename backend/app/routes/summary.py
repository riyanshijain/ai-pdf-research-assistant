from fastapi import APIRouter
from pydantic import BaseModel
from app.services.rag_service import summarize

router = APIRouter()


class SummaryRequest(BaseModel):
    doc_name: str

@router.post("/summarize")
def summarize_doc(request: SummaryRequest):
    summary = summarize(request.doc_name)
    return {"doc_name": request.doc_name, "summary": summary}