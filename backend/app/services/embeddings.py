"""
Wraps a local sentence-transformers model so the RAG pipeline never depends
on an external API key just to index and retrieve documents.
The model is lazily loaded once per process.
"""
from functools import lru_cache
from typing import List

import numpy as np

from app.config import settings


@lru_cache(maxsize=1)
def _get_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(settings.embedding_model)


def embed_texts(texts: List[str]) -> List[List[float]]:
    if not texts:
        return []
    model = _get_model()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(vectors).tolist()


def embed_query(text: str) -> List[float]:
    return embed_texts([text])[0]
