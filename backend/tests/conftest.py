"""
Lightweight tests that exercise pure-Python logic (chunking, text extraction)
without requiring a live Postgres/pgvector instance. Full integration tests
against the real database run inside docker-compose (see README).
"""
import pytest


@pytest.fixture
def sample_text():
    return " ".join([f"word{i}" for i in range(50)])
