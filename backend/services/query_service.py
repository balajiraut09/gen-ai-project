from __future__ import annotations

from uuid import uuid4

from backend.embeddings.provider import EmbeddingProvider
from backend.llm.orchestrator import RagOrchestrator
from backend.models.schemas import QueryRequest, QueryResponse
from backend.retrievers.hybrid import HybridRetriever
from backend.services.cache import JsonCache
from backend.utils.config import Settings


class QueryService:
    def __init__(
        self,
        settings: Settings,
        embeddings: EmbeddingProvider,
        retriever: HybridRetriever,
        orchestrator: RagOrchestrator,
        cache: JsonCache,
    ) -> None:
        self.settings = settings
        self.embeddings = embeddings
        self.retriever = retriever
        self.orchestrator = orchestrator
        self.cache = cache

    async def answer(self, payload: QueryRequest) -> QueryResponse:
        cache_key = f"v2:{payload.mode}:{payload.question}:{','.join(payload.filters.document_ids or []) if payload.filters else ''}"
        cached = self.cache.get(cache_key)
        if cached:
            return QueryResponse.model_validate(cached)

        query_embedding = self.embeddings.embed([payload.question])[0]
        chunks = self.retriever.search(
            query_embedding,
            payload.question,
            document_ids=payload.filters.document_ids if payload.filters else None,
            limit=self.settings.top_k,
        )
        if not chunks or (chunks[0].score or 0) < 0.12:
            response = QueryResponse(
                answer="I don't know based on the indexed sources.",
                data={"mode": payload.mode, "reason": "insufficient_grounding"},
                sources=[],
                confidence=0.15,
                request_id=uuid4().hex,
            )
            self.cache.set(cache_key, response.model_dump(mode="json"))
            return response
        answer, data = self.orchestrator.answer(payload, chunks)
        confidence = round(min(max(sum((chunk.score or 0) for chunk in chunks) / (len(chunks) or 1), 0.15), 0.98), 2)
        response = QueryResponse(
            answer=answer,
            data=data,
            sources=chunks,
            confidence=confidence,
            request_id=uuid4().hex,
        )
        self.cache.set(cache_key, response.model_dump(mode="json"))
        return response
