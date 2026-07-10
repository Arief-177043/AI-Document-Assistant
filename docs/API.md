# API Documentation — AI Document Assistant (RAG)

Interactive docs are also served live at `http://localhost:8000/api/docs`
(Swagger UI) and `http://localhost:8000/api/redoc` (ReDoc) once the backend
is running. This file is a static reference.

Base URL: `http://localhost:8000/api/v1`

---

## `GET /health`

Returns service and dependency status.

**Response 200**
```json
{
  "status": "ok",
  "database": "connected",
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "llm_configured": false
}
```

---

## `POST /documents`

Upload a document for ingestion. The file is synchronously extracted,
chunked, embedded, and stored — the response reflects the final status.

**Request**: `multipart/form-data`

| Field | Type | Required | Notes |
|---|---|---|---|
| `file` | file | yes | `.pdf`, `.docx`, `.txt`, `.md`. Max size set by `MAX_UPLOAD_MB` (default 20MB). |

**Response 201**
```json
{
  "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "filename": "company_handbook.txt",
  "content_type": "text/plain",
  "size_bytes": 915,
  "status": "ready",
  "error_message": null,
  "created_at": "2026-07-10T12:00:00Z",
  "chunk_count": 3
}
```

`status` is one of `processing`, `ready`, `failed`. If `failed`,
`error_message` explains why (e.g. unsupported file type, no extractable
text).

**Errors**
- `413` — file exceeds `MAX_UPLOAD_MB`.

---

## `GET /documents`

List all uploaded documents, most recent first.

**Response 200**
```json
{
  "documents": [ { "...": "DocumentOut objects, see above" } ],
  "total": 2
}
```

---

## `GET /documents/{document_id}`

Fetch a single document's metadata and status.

**Response 200**: `DocumentOut` (see above)
**Errors**: `404` if not found.

---

## `DELETE /documents/{document_id}`

Deletes a document and all of its associated chunks (cascade).

**Response**: `204 No Content`
**Errors**: `404` if not found.

---

## `GET /documents/meta/supported-types`

Returns the list of MIME types the ingestion pipeline accepts.

**Response 200**
```json
{ "supported_content_types": ["application/pdf", "text/markdown", "text/plain", "..."] }
```

---

## `POST /query`

Ask a question. Retrieves the most relevant chunks via cosine similarity
search over embeddings, then synthesizes an answer. If no `OPENAI_API_KEY`
is configured, the endpoint still works — it returns the raw retrieved
excerpts instead of an LLM-generated answer (`llm_used: false`).

**Request**
```json
{
  "question": "How many PTO days do employees get?",
  "document_ids": null,
  "top_k": 4
}
```

| Field | Type | Required | Notes |
|---|---|---|---|
| `question` | string | yes | 1–2000 chars |
| `document_ids` | array[uuid] | no | Restrict retrieval to specific documents |
| `top_k` | integer | no | Overrides default `TOP_K` chunks retrieved |

**Response 200**
```json
{
  "question": "How many PTO days do employees get?",
  "answer": "Full-time employees accrue 18 days of paid time off per year... [1]",
  "sources": [
    {
      "document_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
      "filename": "company_handbook.txt",
      "chunk_index": 2,
      "content": "Section 3: Paid Time Off\nFull-time employees accrue 18 days...",
      "score": 0.83
    }
  ],
  "llm_used": true
}
```

---

## Error format

All errors follow FastAPI's default shape:
```json
{ "detail": "human readable message" }
```

## Authentication

This reference implementation has no authentication layer — add one
(e.g. an API-key middleware or OAuth2 reverse proxy) before deploying
publicly. See README.md "Security notes".
