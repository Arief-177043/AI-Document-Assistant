# AI Document Assistant (RAG)

Upload documents (PDF, DOCX, TXT, MD), index them with local embeddings,
and ask natural-language questions answered with Retrieval-Augmented
Generation. Runs fully offline out of the box (no API key required) and
upgrades to AI-generated answers when an `OPENAI_API_KEY` is provided.

![Architecture](docs/architecture-diagram.png)

## Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + Vite, served by nginx |
| Backend | FastAPI (Python 3.11), SQLAlchemy |
| Database | PostgreSQL 16 + `pgvector` |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` (local, CPU) |
| Answer generation | OpenAI Chat Completions (optional) |
| Orchestration | Docker Compose |
| CI | GitHub Actions |

## Quick start

```bash
git clone <this-repo>
cd AI-Document-Assistant-RAG
cp .env.example .env          # edit if you want to add an OPENAI_API_KEY
docker-compose up --build
```

Once containers are healthy:

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

> First boot downloads the ~90MB embedding model on the backend's first
> request — subsequent starts are fast. The database schema is created
> automatically on backend startup (and mirrored in `db/init.sql`).

### Load sample data

```bash
pip install requests
python scripts/seed_data.py --base-url http://localhost:8000
```

This uploads the two sample files in `data/sample_documents/` so you can
immediately try questions like *"How many PTO days do employees get?"* or
*"Is the Acme Explorer waterproof?"*.

## Running without Docker (local dev)

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export POSTGRES_HOST=localhost   # point at a local/dockerized Postgres+pgvector
uvicorn app.main:app --reload
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

## Project structure

```
AI-Document-Assistant-RAG/
├── backend/                 FastAPI service
│   ├── app/
│   │   ├── main.py          App entrypoint, router registration
│   │   ├── config.py        Environment-driven settings
│   │   ├── database.py      SQLAlchemy engine/session
│   │   ├── models.py        ORM models (documents, chunks, query_logs)
│   │   ├── schemas.py       Pydantic request/response models
│   │   ├── routers/         health, documents, query endpoints
│   │   ├── services/        embeddings, llm, rag pipeline
│   │   └── utils/           text extraction, chunking
│   ├── tests/                Pytest unit + smoke tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 React + Vite SPA
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── components/       DocumentUpload, DocumentList, ChatInterface
│   ├── package.json
│   ├── nginx.conf
│   └── Dockerfile
├── db/init.sql               Standalone SQL schema (mirrors ORM)
├── data/sample_documents/    Sample text files for testing
├── scripts/seed_data.py      Uploads sample data via the API
├── docs/
│   ├── API.md                 Full API reference
│   ├── architecture-diagram.png / .svg / .mmd
│   └── er-diagram.png / .svg / .mmd
├── postman/*.postman_collection.json
├── .github/workflows/ci.yml
├── docker-compose.yml
├── .env.example
└── README.md
```

## How it works

1. **Ingest**: a file is uploaded, text is extracted (`pypdf` / `python-docx`
   / plain read), split into overlapping word-window chunks, embedded
   locally with a sentence-transformers model, and stored in Postgres with
   a `pgvector` column.
2. **Retrieve**: a question is embedded with the same model; the top-K
   chunks are fetched via cosine-similarity ANN search (`ivfflat` index).
3. **Generate**: retrieved chunks are passed as context to an LLM
   (OpenAI) to synthesize a cited answer. If no API key is configured,
   the raw top chunks are returned directly so the app is still useful.

See [`docs/API.md`](docs/API.md) for the full endpoint reference and
[`docs/er-diagram.png`](docs/er-diagram.png) / [`docs/architecture-diagram.png`](docs/architecture-diagram.png)
for the schema and system diagrams.

## Configuration

All configuration is via environment variables — see [`.env.example`](.env.example)
for the full list. Nothing besides Docker is required to run the app;
`OPENAI_API_KEY` is optional and only affects answer synthesis quality.

## Testing

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

Unit tests cover chunking and text extraction without requiring a live
database. A database-backed smoke test (`test_health.py`) runs when
`RUN_INTEGRATION_TESTS=1` and a Postgres instance is reachable — this is
exercised automatically in the `docker-build` CI job.

## Security notes

This is a reference implementation. Before production use, add:
- Authentication/authorization on all endpoints
- Rate limiting on `/query` and `/documents`
- Virus scanning on uploads
- TLS termination (e.g. behind a reverse proxy)
- Secrets management instead of plain `.env` files

## License

MIT — see individual file headers for third-party model/license notes
(sentence-transformers models are Apache-2.0 licensed).
