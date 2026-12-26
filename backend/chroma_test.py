import os
import chromadb
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def embed(texts):
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts
    )
    return [e.values for e in result.embeddings]

# 1. In-memory database aur collection banao
db = chromadb.Client()
collection = db.create_collection(name="test")

# 2. Kuch documents store karo
docs = [
    "Private banks report the most fraud cases in India.",
    "Public sector banks bear the highest fraud losses.",
    "The stock market rose due to tech stocks.",
    "Climate change affects global weather patterns.",
]

collection.add(
    ids=["d0", "d1", "d2", "d3"],
    documents=docs,
    embeddings=embed(docs),
    metadatas=[{"page_number": 1}, {"page_number": 1}, {"page_number": 2}, {"page_number": 3}],
)

# 3. Sawal pucho
question = "What is happening with the weather?"
hits = collection.query(
    query_embeddings=embed([question]),
    n_results=2,
)

print(hits["documents"][0])
print(hits["metadatas"][0])
print(hits["distances"][0])