-- =====================================================================
-- AI Document Assistant (RAG) — Database Schema
-- This file is auto-mounted into the Postgres container on first boot
-- (docker-entrypoint-initdb.d) AND mirrors what SQLAlchemy creates at
-- backend startup, so the schema is documented and reproducible outside
-- of the ORM too.
-- =====================================================================

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ---------------------------------------------------------------------
-- documents: one row per uploaded file
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS documents (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    filename        VARCHAR(512) NOT NULL,
    content_type    VARCHAR(128) NOT NULL,
    size_bytes      INTEGER NOT NULL DEFAULT 0,
    status          VARCHAR(32) NOT NULL DEFAULT 'processing'
                        CHECK (status IN ('processing', 'ready', 'failed')),
    error_message   TEXT,
    created_at      TIMESTAMP NOT NULL DEFAULT now(),
    updated_at      TIMESTAMP NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------
-- chunks: text chunks + embeddings derived from a document
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS chunks (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    document_id     UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index     INTEGER NOT NULL,
    content         TEXT NOT NULL,
    embedding       VECTOR(384),  -- all-MiniLM-L6-v2 output dimension
    created_at      TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_chunks_document_id ON chunks(document_id);

-- Approximate nearest-neighbor index for fast cosine similarity search.
-- IVFFlat requires ANALYZE after data is loaded for best planner stats.
CREATE INDEX IF NOT EXISTS idx_chunks_embedding_cosine
    ON chunks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

-- ---------------------------------------------------------------------
-- query_logs: audit trail of questions asked and answers returned
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS query_logs (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    question            TEXT NOT NULL,
    answer              TEXT,
    source_chunk_ids    UUID[],
    created_at          TIMESTAMP NOT NULL DEFAULT now()
);
