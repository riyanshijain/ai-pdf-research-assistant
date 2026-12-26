import os
import re
import pymupdf
import chromadb
from dotenv import load_dotenv
from google import genai

# ---------- PART A: Setup ----------
load_dotenv()
gemini = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def embed(texts):
    result = gemini.models.embed_content(
        model="gemini-embedding-001",
        contents=texts
    )
    return [e.values for e in result.embeddings]

# ---------- PART B: Chunking (test_pdf.py se) ----------
def chunk_text(text, chunk_size=800, overlap=100):
    chunks = []
    step = chunk_size - overlap
    start = 0
    while start < len(text):
        chunks.append(text[start:start + chunk_size])
        start += step
    return chunks

def chunk_pages(pages_data, chunk_size=800, overlap=100):
    all_chunks = []
    for page in pages_data:
        for chunk in chunk_text(page["text"], chunk_size, overlap):
            all_chunks.append({"page_number": page["page_number"], "text": chunk})
    return all_chunks

# ---------- PART C: PDF se pages_data (test_pdf.py se) ----------
doc = pymupdf.open("Summary.pdf")
pages_data = []
for i in range(len(doc)):
    text = doc[i].get_text()
    text = re.sub(r"【.*?】", "", text)
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    pages_data.append({"page_number": i + 1, "text": text})

all_chunks = chunk_pages(pages_data)

# ---------- PART D: Chroma mein store (NAYA) ----------
db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection(name="pdf_chunks")

ids = []
documents = []
metadatas = []
for idx, c in enumerate(all_chunks):
    ids.append(f"chunk_{idx}")
    documents.append(c["text"])
    metadatas.append({"page_number": c["page_number"]})

collection.add(
    ids=ids,
    documents=documents,
    embeddings=embed(documents),
    metadatas=metadatas,
)
print("Stored chunks:", collection.count())

# ---------- PART E: Search test ----------
q = "How much did fraud cases increase in FY2024?"
hits = collection.query(query_embeddings=embed([q]), n_results=3)

for doc_text, meta in zip(hits["documents"][0], hits["metadatas"][0]):
    print("Page", meta["page_number"], ":", doc_text[:150])
    print("---")