# AI PDF Research Assistant

Upload PDFs and chat with them. Get context-based answers with page references, document summaries, and auto-generated MCQs, powered by RAG (Retrieval-Augmented Generation).

## Features

- Upload multiple PDFs
- Chat with a selected PDF, answers cite page numbers
- One-click document summary
- Auto-generated MCQ quiz with answer checking
- Answers grounded only in the document (reduces hallucination)

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React (Vite), Tailwind CSS, react-markdown |
| Backend | Python, FastAPI, Uvicorn |
| PDF Processing | PyMuPDF |
| Embeddings | Gemini Embedding API |
| Vector Database | ChromaDB |
| LLM | Google Gemini |

## How It Works

**Ingestion (on PDF upload):**

```
PDF -> extract text (page-wise) -> clean -> chunk (800 chars, 100 overlap)
    -> embed -> store in ChromaDB (text + vector + page number + doc name)
```

**Query (on every question):**

```
Question -> embed -> ChromaDB similarity search (filtered by doc name, top 4)
         -> build prompt with context -> Gemini -> answer + page references
```

## Project Structure

```
backend/
  app/
    main.py            # FastAPI app, CORS, routers
    core/config.py     # Gemini client, models, ChromaDB collection
    services/          # PDF processing and RAG logic
    routes/            # API endpoints
  experiments/         # Learning scripts
frontend/
  src/App.jsx          # React UI
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /documents | List uploaded PDFs |
| POST | /upload | Upload and ingest a PDF |
| POST | /chat | Ask a question about a PDF |
| POST | /summarize | Summarize a PDF |
| POST | /mcqs | Generate MCQs from a PDF |

## Setup

### Prerequisites
- Python 3.11+
- Node.js (LTS)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com)

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

Create a `.env` file in `backend/` (copy from `.env.example`) and add your key:

```
GEMINI_API_KEY=your_api_key_here
```

Run the server:

```bash
uvicorn app.main:app --reload
```

Backend runs at http://localhost:8000 (API docs at /docs).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at http://localhost:5173.

## Notes
- The `.env` file is git-ignored. Never commit your API key.
- Uploaded PDFs and the ChromaDB data are stored locally and not tracked by Git.