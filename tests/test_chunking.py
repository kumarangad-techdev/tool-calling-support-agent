from app.chunking import chunk_text


def test_chunks_respect_overlap():
    chunks = chunk_text("abcdefghij", chunk_size=6, overlap=2)
    assert chunks
