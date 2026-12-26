import os
import math
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def dot(a, b):
    total = 0
    for i in range(len(a)):
        total += a[i] * b[i]
    return total

def magnitude(a):
    return math.sqrt(dot(a, a))

def cosine_similarity(a, b):
    return dot(a, b) / (magnitude(a) * magnitude(b))

texts = [
    "Bank fraud cases have increased in India",
    "The government is taking measures to curb it.",
    "The stock market has seen a significant rise in tech stocks recently.",
    "Climate change is affecting global weather patterns.",
]

result = client.models.embed_content(
    model="gemini-embedding-001",
    contents=texts
)

v = [e.values for e in result.embeddings]

print("fraud vs government:", cosine_similarity(v[0], v[1]))
print("fraud vs stocks:", cosine_similarity(v[0], v[2]))
print("fraud vs climate:", cosine_similarity(v[0], v[3]))