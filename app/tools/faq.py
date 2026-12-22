from app.config import get_settings
from app.embeddings import embed_texts
from app.schemas import FAQArgs
from app.tools import register
from app.vectorstore import VectorStore


@register("search_faq", FAQArgs)
def search_faq(query: str) -> dict:
    settings = get_settings()
    vector = embed_texts([query], settings.BATCH_SIZE)[0]
    store = VectorStore(settings.ZILLIZ_URI, settings.ZILLIZ_TOKEN, settings.COLLECTION)
    hits = store.search(vector, settings.RETRIEVAL_CANDIDATE_K)
    results = [
        {
            "text": hit["entity"].get("text", ""),
            "source": hit["entity"].get("source", ""),
            "score": hit["distance"],
        }
        for hit in hits[: settings.RETRIEVAL_TOP_K]
    ]
    if settings.MIN_RELEVANCE_SCORE is not None and (
        not results or results[0]["score"] < settings.MIN_RELEVANCE_SCORE
    ):
        return {"ok": True, "answer": "No relevant FAQ.", "results": []}
    return {"ok": True, "results": results}
