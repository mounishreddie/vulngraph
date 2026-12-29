"""Liveness and readiness probes for AWS ALB / Kubernetes."""

from typing import Annotated

from fastapi import APIRouter, Depends

from vulngraph.config import Settings, get_settings

router = APIRouter(prefix="/health", tags=["health"])
SettingsDep = Annotated[Settings, Depends(get_settings)]


@router.get("/live")
async def liveness(settings: SettingsDep) -> dict[str, str]:
    """Lightweight liveness check — never calls external services."""
    return {"status": "ok", "version": settings.app_version}


@router.get("/ready")
async def readiness(settings: SettingsDep) -> dict[str, object]:
    """Readiness check — DB/Qdrant/Neo4j/Redis checks will plug in here."""
    checks: dict[str, str] = {}
    return {
        "status": "ready",
        "env": settings.app_env,
        "version": settings.app_version,
        "checks": checks,
    }
