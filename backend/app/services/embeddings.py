import hashlib
import math
from functools import lru_cache

from app.core.config import settings


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(settings.embedding_model_name)


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    vectors = _model().encode(texts, normalize_embeddings=True)
    return [vector.tolist() for vector in vectors]


def deterministic_test_embedding(text: str, dimensions: int = 384) -> list[float]:
    """Tiny deterministic fallback for tests that should not download a model."""
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    values = [((digest[i % len(digest)] / 255.0) * 2) - 1 for i in range(dimensions)]
    norm = math.sqrt(sum(value * value for value in values)) or 1
    return [value / norm for value in values]

