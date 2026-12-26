import json
from app.core.config import client, collection, LLM_MODEL, EMBEDDING_MODEL


def embed(texts):
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts
    )
    return [e.values for e in result.embeddings]


def ask(question, doc_name):
    hits = collection.query(
    query_embeddings=embed([question]),
    n_results=4,
    where={"doc_name": doc_name},
)
    docs = hits["documents"][0]
    metas = hits["metadatas"][0]

    context = ""
    for d, m in zip(docs, metas):
        context += f"[Page {m['page_number']}] {d}\n\n"

    prompt = f"""You are a helpful research assistant.
Answer the question using ONLY the context below.
If the answer is not in the context, say "I could not find this in the document."
Mention the page numbers you used.

CONTEXT:
{context}

QUESTION: {question}"""

    response = client.models.generate_content(
        model=LLM_MODEL,
        contents=prompt
    )
    return response.text


def store_chunks(chunks, doc_name):
    ids = []
    documents = []
    metadatas = []
    for idx, c in enumerate(chunks):
        ids.append(f"{doc_name}_chunk_{idx}")
        documents.append(c["text"])
        metadatas.append({"page_number": c["page_number"], "doc_name": doc_name})

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embed(documents),
        metadatas=metadatas,
    )
    return len(chunks)

def get_all_chunks(doc_name):
    data = collection.get(where={"doc_name": doc_name})
    return data["documents"], data["metadatas"]

def summarize(doc_name):
    docs, metas = get_all_chunks(doc_name)

    context = ""
    for d, m in zip(docs, metas):
        context += f"[Page {m['page_number']}] {d}\n\n"

    prompt = f"""You are a helpful research assistant.
    Write a clear summary of the document using ONLY the text below.
    Use 5-7 bullet points covering the key findings.

DOCUMENT:
{context}"""

    response = client.models.generate_content(
        model=LLM_MODEL,
        contents=prompt
    )
    return response.text


def generate_mcqs(doc_name, count=5):
    docs, metas = get_all_chunks(doc_name)

    context = ""
    for d, m in zip(docs, metas):
        context += f"[Page {m['page_number']}] {d}\n\n"

    prompt = f"""You are a quiz creator.
Create {count} multiple choice questions using ONLY the text below.
Return ONLY a JSON list, no extra text, in this exact format:
[
  {{"question": "...", "options": ["A", "B", "C", "D"], "answer_index": 0, "page": 1}}
]

DOCUMENT:
{context}"""
    response = client.models.generate_content(
        model=LLM_MODEL,
        contents=prompt
    )

    text = response.text.strip()
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(text)

def list_documents():
    data = collection.get()
    metas = data["metadatas"]
    names = set()
    for m in metas:
        name = m.get("doc_name")
        if name:
            names.add(name)

    return sorted(names)