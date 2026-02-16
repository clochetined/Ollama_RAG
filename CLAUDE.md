# Ollama RAG - Local Knowledge System

## Architecture
- **DDD + Clean Architecture**: domain → usecases → infrastructure → api
- **Backend**: FastAPI (Python, Poetry)
- **Frontend**: Next.js 14+ App Router, Tailwind CSS, Shadcn UI
- **Vector DB**: Qdrant (collection: `rakuten_knowledge`, dim=1024, cosine)
- **Embedding**: BAAI/bge-m3 via HuggingFace
- **LLM**: Ollama (primary: qwen2.5:14b, fallback: llama3)
- **Chat history**: SQLite via aiosqlite

## Key Conventions
- Backend package manager: Poetry
- Frontend package manager: npm
- Chat streaming: SSE (Server-Sent Events)
- Chunking: SentenceSplitter (512 tokens, 50 overlap)
- Response mode: compact

## Running
```bash
docker-compose up -d          # Start Qdrant
cd backend && poetry run uvicorn app.main:app --reload  # Backend :8000
cd frontend && npm run dev    # Frontend :3000
```
