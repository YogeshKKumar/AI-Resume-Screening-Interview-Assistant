import hashlib
import math

from app.core.config import get_settings


class EmbeddingService:
    def __init__(self) -> None:
        self._model = None

    def _load_model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer

                self._model = SentenceTransformer(get_settings().embedding_model)
            except Exception:
                self._model = False
        return self._model

    def embed(self, text: str) -> list[float]:
        model = self._load_model()
        if model:
            return [float(x) for x in model.encode([text], normalize_embeddings=True)[0]]
        buckets = [0.0] * 384
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode()).digest()
            idx = int.from_bytes(digest[:2], "big") % len(buckets)
            buckets[idx] += 1.0
        norm = math.sqrt(sum(x * x for x in buckets)) or 1.0
        return [x / norm for x in buckets]

    @staticmethod
    def cosine(a: list[float], b: list[float]) -> float:
        length = min(len(a), len(b))
        return float(sum(a[i] * b[i] for i in range(length)))
