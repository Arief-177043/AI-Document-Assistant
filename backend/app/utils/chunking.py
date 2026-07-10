"""
Splits long text into overlapping chunks suitable for embedding + retrieval.
Uses a simple word-based sliding window (fast, dependency-free, good enough
for a general-purpose document assistant).
"""
from typing import List


def chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]:
    words = text.split()
    if not words:
        return []

    if overlap >= chunk_size:
        overlap = max(0, chunk_size // 4)

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk.strip())
        if end == len(words):
            break
        start = end - overlap

    return chunks
