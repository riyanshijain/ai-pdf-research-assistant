from fastapi import APIRouter
from pydantic import BaseModel
from app.services.rag_service import generate_mcqs

router = APIRouter()


class MCQRequest(BaseModel):
    doc_name: str
    count: int = 5
    
@router.post("/mcqs")
def create_mcqs(request: MCQRequest):
    mcqs = generate_mcqs(request.doc_name, request.count)
    return {"doc_name": request.doc_name, "mcqs": mcqs}