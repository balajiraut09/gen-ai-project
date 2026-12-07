from __future__ import annotations

import math
from collections import Counter


class EmbeddingProvider:
    """Fallback-friendly embedding provider.

    If sentence-transformers is available, it can be swapped in later without changing callers.
    """

    dimension = 128

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._hash_embed(text) for text in texts]

    def _hash_embed(self, text: str) -> list[float]:
        counts = Counter(token.lower() for token in text.split())
        vector = [0.0] * self.dimension
        for token, count in counts.items():
            vector[hash(token) % self.dimension] += float(count)
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]
