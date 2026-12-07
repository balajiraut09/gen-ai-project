from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from backend.embeddings.provider import EmbeddingProvider
from backend.models.schemas import ChunkMetadata, DocumentMetadataResponse
from backend.pipelines.ingestion import DocumentPipeline
from backend.retrievers.hybrid import HybridRetriever
from backend.utils.config import Settings
from backend.utils.hashing import sha256_bytes


class DocumentService:
    def __init__(
        self,
        settings: Settings,
        pipeline: DocumentPipeline,
        embeddings: EmbeddingProvider,
        retriever: HybridRetriever,
    ) -> None:
        self.settings = settings
        self.pipeline = pipeline
        self.embeddings = embeddings
        self.retriever = retriever
        self.metadata_path = settings.metadata_path
        if not self.metadata_path.exists():
            self.metadata_path.write_text("[]")

    async def ingest_uploads(self, files: list[UploadFile]) -> list[DocumentMetadataResponse]:
        documents: list[DocumentMetadataResponse] = []
        for file in files:
            payload = await file.read()
            digest = sha256_bytes(payload)
            existing = self._find_by_sha256(digest)
            if existing:
                documents.append(existing)
                continue
            document_id = uuid4().hex[:12]
            destination = self.settings.upload_dir / f"{document_id}-{file.filename}"
            destination.write_bytes(payload)
            text, pages = self.pipeline.extract_text(destination)
            status = "indexed" if text else "processing_failed"
            if text:
                chunks = self.pipeline.build_chunks(
                    text,
                    document_id=document_id,
                    max_tokens=self.settings.max_chunk_tokens,
                    overlap=self.settings.chunk_overlap,
                )
                embeddings = self.embeddings.embed([chunk["text"] for chunk in chunks]) if chunks else []
                for chunk_payload, embedding in zip(chunks, embeddings):
                    self.retriever.add(ChunkMetadata.model_validate(chunk_payload), embedding)
            record = DocumentMetadataResponse(
                id=document_id,
                filename=file.filename or destination.name,
                sha256=digest,
                pages=pages,
                upload_time=datetime.now(timezone.utc),
                status=status,
                summary=text[:200] if text else "PDF extraction failed. Install PyMuPDF or add an OCR/parser backend.",
            )
            documents.append(record)
            self._append_metadata(record)
        return documents

    def list_documents(self) -> list[DocumentMetadataResponse]:
        return [DocumentMetadataResponse.model_validate(item) for item in json.loads(self.metadata_path.read_text())]

    def get_document(self, document_id: str) -> DocumentMetadataResponse | None:
        for item in self.list_documents():
            if item.id == document_id:
                return item
        return None

    def _find_by_sha256(self, sha256: str) -> DocumentMetadataResponse | None:
        for item in self.list_documents():
            if item.sha256 == sha256:
                return item
        return None

    def _append_metadata(self, record: DocumentMetadataResponse) -> None:
        rows = json.loads(self.metadata_path.read_text())
        rows.append(record.model_dump(mode="json"))
        self.metadata_path.write_text(json.dumps(rows, indent=2))
