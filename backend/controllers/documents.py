from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from backend.controllers.dependencies import get_container, require_api_key
from backend.models.schemas import DocumentMetadataResponse, UploadResponse
from backend.services.registry import ServiceContainer

router = APIRouter(tags=["documents"])


@router.post("/upload", response_model=UploadResponse, dependencies=[Depends(require_api_key)])
async def upload_documents(
    files: list[UploadFile] = File(...),
    container: ServiceContainer = Depends(get_container),
) -> UploadResponse:
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    documents = await container.document_service.ingest_uploads(files)
    return UploadResponse(documents=documents)


@router.get("/docs", response_model=list[DocumentMetadataResponse], dependencies=[Depends(require_api_key)])
async def list_documents(container: ServiceContainer = Depends(get_container)) -> list[DocumentMetadataResponse]:
    return container.document_service.list_documents()


@router.get("/docs/{document_id}", response_model=DocumentMetadataResponse, dependencies=[Depends(require_api_key)])
async def get_document(
    document_id: str,
    container: ServiceContainer = Depends(get_container),
) -> DocumentMetadataResponse:
    document = container.document_service.get_document(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document
