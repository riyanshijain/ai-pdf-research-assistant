import os
import chromadb
from dotenv import load_dotenv
from google import genai

load_dotenv()

LLM_MODEL =  "gemini-3.5-flash-lite"
EMBEDDING_MODEL = "gemini-embedding-001"

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection(name="pdf_chunks")