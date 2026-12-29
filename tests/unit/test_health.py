"""Unit tests for API foundation: health probes, request IDs, and timing."""

from fastapi.testclient import TestClient

from vulngraph.api.main import create_app
from vulngraph.config import Settings


def make_client() -> TestClient:
    settings = Settings(app_env="local", app_version="0.1.0-test", log_json=False)
    return TestClient(create_app(settings=settings))


def test_liveness_returns_ok_and_version() -> None:
    client = make_client()
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0-test"}
    assert "X-Request-ID" in response.headers
    assert "X-Process-Time-Ms" in response.headers


def test_request_id_is_propagated_from_header() -> None:
    client = make_client()
    response = client.get("/health/live", headers={"X-Request-ID": "trace-abc-123"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "trace-abc-123"


def test_readiness_returns_ready_state() -> None:
    client = make_client()
    response = client.get("/health/ready")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert body["env"] == "local"
    assert body["checks"] == {}
