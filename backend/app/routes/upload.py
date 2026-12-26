import os
import shutil
from app.services.pdf_service import extract_pages, chunk_pages
from app.services.rag_service import store_chunks
from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    save_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)



    pages = extract_pages(save_path)
    chunks = chunk_pages(pages)
    doc_name = os.path.splitext(file.filename)[0]
    count = store_chunks(chunks, doc_name)

    return {"filename": file.filename, "pages": len(pages), "chunks_stored": count}