"""Health endpoint tests."""

import pytest
from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    """GET /api/v1/health returns 200 and detail=ok."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"detail": "ok"}


def test_health_no_auth_required(client: TestClient) -> None:
    """GET /api/v1/health does not require API key authentication."""
    # Health endpoint should work without API key
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"detail": "ok"}


def test_health_with_api_key(client: TestClient, api_key: str) -> None:
    """GET /api/v1/health works with API key (but doesn't require it)."""
    response = client.get(
        "/api/v1/health",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    assert response.json() == {"detail": "ok"}
