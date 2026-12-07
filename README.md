# Production-Grade AI Document Assistant

Open-source multi-document RAG platform built with FastAPI, React, Tailwind, and clean service boundaries. The project is structured to look like a professional portfolio build while staying runnable with free tooling only.

## Highlights

- Multi-file upload with SHA-256 hashing and persisted document metadata
- Layered ingestion pipeline with extraction, chunking, deduplication, provenance-ready chunk records, and pluggable OCR/table extraction points
- Hybrid retrieval abstraction with semantic plus lexical scoring and disk-persisted index data
- Streaming query endpoint returning answer text, structured data, sources, and confidence
- Resume-ready frontend with upload flow, document sidebar, and chat interface
- Docker Compose, environment sample, and a starter test for chunking behavior

## Tech Stack

- Backend: FastAPI, Pydantic Settings, Python service/retriever/orchestration layers
- Frontend: React, TypeScript, Vite, Tailwind CSS
- Retrieval: pluggable embedding provider plus local persisted hybrid index
- Optional production extensions: FAISS, Redis, Tesseract, PyMuPDF, Camelot, Ollama, Groq, Celery

## Project Structure

```text
backend/
  controllers/
  embeddings/
  llm/
  models/
  pipelines/
  retrievers/
  services/
  tests/
  utils/
frontend/
  src/components/
  src/hooks/
  src/pages/
  src/services/
  src/styles/
```

## Local Setup

### Backend

```bash
cd /path/to/Gen\ AI\ project
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
PYTHONPATH=. python3 -m uvicorn backend.main:app --reload
```

PDF extraction now uses `marker` on CPU via the `marker-pdf` package. The first install can take longer than the lightweight backend dependencies because it pulls in document-model dependencies.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Copy `.env.example` to `.env` at the repo root and adjust values if needed.

### Docker Compose

```bash
docker compose up --build
```

## API

All API routes require `x-api-key`.

### Upload documents

```bash
curl -X POST http://localhost:8000/api/upload \
  -H "x-api-key: local-dev-key" \
  -F "files=@/path/to/report.pdf"
```

### List documents

```bash
curl http://localhost:8000/api/docs -H "x-api-key: local-dev-key"
```

### Query the corpus

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -H "x-api-key: local-dev-key" \
  -d '{"question":"Summarize the key deadlines across the uploaded documents.","mode":"qa"}'
```

## Notes On Production Extensions

- Replace the fallback embedding provider with `sentence-transformers` models such as `all-MiniLM-L6-v2`
- Swap the JSON-backed hybrid retriever with FAISS plus BM25 and cross-encoder reranking
- Add Redis-backed cache, Celery workers, OCR with Tesseract, and table extraction with Camelot
- Connect the orchestration layer to Ollama or another open model runtime for full generative answers

## Testing

```bash
PYTHONPATH=. pytest backend/tests
```

## Recommended Open-Source Upgrades

```text
Embeddings: sentence-transformers/all-MiniLM-L6-v2 or BAAI/bge-small-en-v1.5
Vector store: FAISS with persisted index files
OCR: Tesseract
Tables: Camelot or Tabula-py
LLM runtime: Ollama serving Mistral or Llama models
Workers: Celery + Redis
```
