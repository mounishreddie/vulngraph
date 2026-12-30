"""SQLAlchemy 2.0 engine and session management for PostgreSQL."""

from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from vulngraph.config import get_settings, to_psycopg_url


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Create pooled SQLAlchemy engine (uses Neon pooled DATABASE_URL)."""
    settings = get_settings()
    dsn = to_psycopg_url(settings.database_url.get_secret_value())
    return create_engine(
        dsn,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Return cached session factory."""
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding one scoped DB session per request."""
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()


def ping_database() -> bool:
    """Execute lightweight SELECT 1 health check against PostgreSQL."""
    with get_engine().connect() as conn:
        result = conn.execute(text("SELECT 1"))
        return bool(result.scalar_one() == 1)
