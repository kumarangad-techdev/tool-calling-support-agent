import logging
from pathlib import Path

from app.config import get_settings
from app.embeddings import embed_texts
from app.vectorstore import VectorStore


def index_faq() -> int:
    settings = get_settings()
    store = VectorStore(settings.ZILLIZ_URI, settings.ZILLIZ_TOKEN, settings.COLLECTION)
    store.ensure_collection()
    documents = []
    for path in sorted(Path("data/faq").glob("*.md")):
        documents.append((path.name, path.read_text(encoding="utf-8")))
    vectors = embed_texts([text for _, text in documents], settings.BATCH_SIZE)
    store.client.insert(
        collection_name=settings.COLLECTION,
        data=[
            {"vector": vector, "text": text, "source": source}
            for vector, (source, text) in zip(vectors, documents)
        ],
    )
    return len(documents)


if __name__ == "__main__":
    logger = logging.getLogger(__name__)
    logging.basicConfig(level=logging.INFO)
    logger.info("Indexed %s FAQ documents", index_faq())
