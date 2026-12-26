import re
import pymupdf


def extract_pages(pdf_path):
    doc = pymupdf.open(pdf_path)
    pages_data = []
    for i in range(len(doc)):
        text = doc[i].get_text()
        text = re.sub(r"【.*?】", "", text)
        text = text.replace("\n", " ")
        text = re.sub(r"\s+", " ", text).strip()
        pages_data.append({"page_number": i + 1, "text": text})
    return pages_data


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