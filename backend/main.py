from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.controllers import documents, health, query
from backend.middleware import RateLimitMiddleware, RequestLoggingMiddleware
from backend.services.registry import build_container
from backend.utils.config import get_settings
from backend.utils.logging import configure_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    app.state.container = build_container()
    yield


settings = get_settings()
app = FastAPI(
    title="Open Document Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(RateLimitMiddleware)

app.include_router(health.router)
app.include_router(documents.router, prefix="/api")
app.include_router(query.router, prefix="/api")
