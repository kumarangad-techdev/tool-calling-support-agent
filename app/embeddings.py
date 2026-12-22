from functools import lru_cache


@lru_cache
def get_embedding_model(model_name: str = "BAAI/bge-m3"):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name, device="cpu")


def embed_texts(texts: list[str], batch_size: int = 16) -> list[list[float]]:
    model = get_embedding_model()
    return model.encode(texts, batch_size=batch_size, normalize_embeddings=True).tolist()
