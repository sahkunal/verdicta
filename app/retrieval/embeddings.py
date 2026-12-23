from functools import lru_cache

from sentence_transformers import SentenceTransformer

MODEL = "BAAI/bge-small-en-v1.5"  # 384 dims, matches the schema
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


@lru_cache
def _model() -> SentenceTransformer:
    return SentenceTransformer(MODEL)


def embed_passages(texts: list[str]):
    return _model().encode(texts, normalize_embeddings=True, batch_size=32)


def embed_query(q: str):
    return _model().encode(QUERY_PREFIX + q, normalize_embeddings=True)