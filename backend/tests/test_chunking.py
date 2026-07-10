from app.utils.chunking import chunk_text


def test_empty_text_returns_no_chunks():
    assert chunk_text("", chunk_size=100, overlap=10) == []


def test_short_text_returns_single_chunk(sample_text):
    chunks = chunk_text(sample_text, chunk_size=100, overlap=10)
    assert len(chunks) == 1
    assert chunks[0] == sample_text


def test_long_text_splits_into_overlapping_chunks():
    words = " ".join(f"w{i}" for i in range(300))
    chunks = chunk_text(words, chunk_size=100, overlap=20)
    assert len(chunks) > 1
    # every chunk should be non-empty
    assert all(c.strip() for c in chunks)
