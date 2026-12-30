"""Typed, environment-driven configuration for VulnGraph."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


def to_psycopg_url(url: str) -> str:
    """Ensure SQLAlchemy uses psycopg v3 driver for PostgreSQL URLs."""
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    return url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    app_name: str = "VulnGraph"
    app_env: Literal["local", "dev", "staging", "prod"] = "local"
    app_version: str = "0.1.0"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_json: bool = False

    # Server
    host: str = "0.0.0.0"
    port: int = Field(default=8000, ge=1, le=65535)

    # Security
    jwt_secret: SecretStr = SecretStr("change-me-in-production")
    auth_policy_version: str = "v1"

    # LLM Routing (added in Phase 3)
    groq_api_key: SecretStr | None = None
    gemini_api_key: SecretStr | None = None

    # PostgreSQL (pooled for app runtime, unpooled/direct for Alembic migrations)
    database_url: SecretStr = SecretStr("postgresql://vulngraph:vulngraph@localhost:5432/vulngraph")
    database_url_unpooled: SecretStr = SecretStr(
        "postgresql://vulngraph:vulngraph@localhost:5432/vulngraph"
    )

    # Other Data Stores (added in Phases 2 & 7)
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: SecretStr | None = None
    qdrant_collection_alias: str = "vulngraph_chunks_active"
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: SecretStr = SecretStr("change-me")
    redis_url: str = "redis://localhost:6379/0"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings singleton."""
    return Settings()
