from dataclasses import dataclass

from backend.embeddings.provider import EmbeddingProvider
from backend.llm.orchestrator import RagOrchestrator
from backend.pipelines.ingestion import DocumentPipeline
from backend.retrievers.hybrid import HybridRetriever
from backend.services.cache import JsonCache
from backend.services.document_service import DocumentService
from backend.services.query_service import QueryService
from backend.utils.config import get_settings


@dataclass
class ServiceContainer:
    document_service: DocumentService
    query_service: QueryService


def build_container() -> ServiceContainer:
    settings = get_settings()
    embeddings = EmbeddingProvider()
    retriever = HybridRetriever(settings.index_dir / "chunks.json")
    pipeline = DocumentPipeline()
    cache = JsonCache(settings.data_dir / "cache/query-cache.json")
    document_service = DocumentService(settings, pipeline, embeddings, retriever)
    query_service = QueryService(settings, embeddings, retriever, RagOrchestrator(), cache)
    return ServiceContainer(document_service=document_service, query_service=query_service)
