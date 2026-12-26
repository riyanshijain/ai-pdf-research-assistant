from fastapi import APIRouter
from app.services.rag_service import list_documents

router = APIRouter()


@router.get("/documents")
def get_documents():
    return {"documents": list_documents()}