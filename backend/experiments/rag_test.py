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

db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection(name="pdf_chunks")

def ask(question):
    # 1. RETRIEVAL
    hits = collection.query(query_embeddings=embed([question]), n_results=4)
    docs = hits["documents"][0]
    metas = hits["metadatas"][0]

    # 2. Context banao (page number ke saath)
    context = ""
    for d, m in zip(docs, metas):
        context += f"[Page {m['page_number']}] {d}\n\n"

    # 3. Prompt
    prompt = f"""You are a helpful research assistant.
Answer the question using ONLY the context below.
If the answer is not in the context, say "I could not find this in the document."
Mention the page numbers you used.

CONTEXT:
{context}

QUESTION: {question}"""

    # 4. GENERATION
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt
    )
    return response.text

print(ask("How much did fraud cases increase in FY2024?"))
print("=" * 40)
print(ask("Who won the cricket world cup?"))
