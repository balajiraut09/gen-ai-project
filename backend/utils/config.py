from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    api_key: str = "local-dev-key"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    data_dir: Path = Path("backend/data")
    upload_dir: Path = Path("backend/data/uploads")
    metadata_path: Path = Path("backend/data/documents.json")
    index_dir: Path = Path("backend/data/indexes")
    redis_url: str = "redis://localhost:6379/0"
    llm_provider: str = "extractive"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    max_chunk_tokens: int = 500
    chunk_overlap: int = 75
    top_k: int = 5
    rate_limit_per_minute: int = 30


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.index_dir.mkdir(parents=True, exist_ok=True)
    return settings
