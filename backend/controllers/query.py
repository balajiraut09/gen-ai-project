import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from backend.controllers.dependencies import get_container, require_api_key
from backend.models.schemas import QueryRequest, QueryResponse
from backend.services.registry import ServiceContainer

router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse, dependencies=[Depends(require_api_key)])
async def query_documents(
    payload: QueryRequest,
    container: ServiceContainer = Depends(get_container),
) -> QueryResponse:
    return await container.query_service.answer(payload)


@router.post("/query/stream", dependencies=[Depends(require_api_key)])
async def stream_query(
    payload: QueryRequest,
    container: ServiceContainer = Depends(get_container),
) -> StreamingResponse:
    async def event_stream():
        response = await container.query_service.answer(payload)
        for token in response.answer.split():
            yield f"data: {json.dumps({'token': token + ' '})}\n\n"
        yield f"data: {json.dumps({'done': True, 'response': response.model_dump()})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
