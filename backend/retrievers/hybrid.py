from __future__ import annotations

import json
import math
from pathlib import Path

from backend.models.schemas import ChunkMetadata


class HybridRetriever:
    def __init__(self, index_path: Path) -> None:
        self.index_path = index_path
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self._rows = self._load()

    def add(self, chunk: ChunkMetadata, embedding: list[float]) -> None:
        self._rows.append({"chunk": chunk.model_dump(), "embedding": embedding})
        self._persist()

    def search(
        self,
        query_embedding: list[float],
        question: str,
        document_ids: list[str] | None = None,
        limit: int = 5,
    ) -> list[ChunkMetadata]:
        query_terms = {term.lower() for term in question.split()}
        ranked: list[tuple[float, ChunkMetadata]] = []
        for row in self._rows:
            chunk = ChunkMetadata.model_validate(row["chunk"])
            if document_ids and chunk.document_id not in document_ids:
                continue
            semantic_score = self._cosine(query_embedding, row["embedding"])
            lexical_score = len(query_terms & {term.lower() for term in chunk.text.split()}) / (len(query_terms) or 1)
            score = (semantic_score * 0.75) + (lexical_score * 0.25)
            ranked.append((score, chunk.model_copy(update={"score": round(score, 4)})))
        ranked.sort(key=lambda item: item[0], reverse=True)
        return [chunk for _, chunk in ranked[:limit]]

    def _persist(self) -> None:
        self.index_path.write_text(json.dumps(self._rows, indent=2))

    def _load(self) -> list[dict]:
        if not self.index_path.exists():
            return []
        return json.loads(self.index_path.read_text())

    @staticmethod
    def _cosine(left: list[float], right: list[float]) -> float:
        dot = sum(a * b for a, b in zip(left, right))
        left_norm = math.sqrt(sum(value * value for value in left)) or 1.0
        right_norm = math.sqrt(sum(value * value for value in right)) or 1.0
        return dot / (left_norm * right_norm)
