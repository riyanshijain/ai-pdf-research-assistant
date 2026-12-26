import pymupdf
import re


def chunk_text(text, chunk_size=800, overlap=100):
    chunks = []
    step = chunk_size - overlap
    start = 0
    while start < len(text):
        chunk = text[start:start + chunk_size]
        chunks.append(chunk)
        start += step
    return chunks

def chunk_pages(pages_data , chunk_size = 800 , overlap = 100):
    all_chunks = []
    for page in pages_data:
        page_chunks = chunk_text(page["text"], chunk_size, overlap)
        for chunk in page_chunks:
            all_chunks.append({"page_number": page["page_number"], "text": chunk})
    return all_chunks

doc = pymupdf.open("Summary.pdf")

pages_data = []
for i in range(len(doc)):
    page = doc[i]
    text = page.get_text()
    text = re.sub(r"【.*?】", "", text)
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    pages_data.append({"page_number": i + 1, "text": text})

print("total pages:", len(pages_data))

chunks = chunk_pages(pages_data)
print("Total chunks:", len(chunks))
print("First chunk:", chunks[0])
print("First chunk length:", len(chunks[0]))