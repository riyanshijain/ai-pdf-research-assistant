from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import chat, upload, summary, mcq, documents

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(upload.router)
app.include_router(summary.router)
app.include_router(mcq.router)
app.include_router(documents.router)


@app.get("/")
def home():
    return {"message": "AI PDF Research Assistant is running"}