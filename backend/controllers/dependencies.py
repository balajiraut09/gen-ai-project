from fastapi import Header, HTTPException, Request, status

from backend.services.registry import ServiceContainer
from backend.utils.config import get_settings


def get_container(request: Request) -> ServiceContainer:
    return request.app.state.container


def require_api_key(x_api_key: str | None = Header(default=None)) -> str:
    settings = get_settings()
    if not x_api_key or x_api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
    return x_api_key
