"""FastAPI application factory with lifespan, request IDs, and timing."""

import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request, Response

from vulngraph.api.routes import health
from vulngraph.config import Settings, get_settings
from vulngraph.logging import configure_logging

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Run startup/shutdown hooks cleanly (supports graceful SIGTERM drain)."""
    settings = get_settings()
    configure_logging(log_level=settings.log_level, json_logs=settings.log_json)
    logger.info("app_starting", env=settings.app_env, version=settings.app_version)
    yield
    logger.info("app_shutting_down")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create a configured FastAPI app instance."""
    cfg = settings or get_settings()
    app = FastAPI(
        title=cfg.app_name,
        version=cfg.app_version,
        description="Multi-tenant LangGraph vulnerability triage, Hybrid RAG, Graph & MCP API.",
        lifespan=lifespan,
    )

    if settings is not None:
        app.dependency_overrides[get_settings] = lambda: settings

    @app.middleware("http")
    async def request_context_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Bind correlation ID and measure latency for every request."""
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - start) * 1000, 2)

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-Ms"] = str(duration_ms)
        logger.info("http_request", status_code=response.status_code, duration_ms=duration_ms)
        return response

    app.include_router(health.router)
    return app


app = create_app()
