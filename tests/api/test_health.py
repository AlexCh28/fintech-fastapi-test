"""Health endpoint tests."""

import pytest
from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    """GET /api/v1/health returns 200 and detail=ok."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"detail": "ok"}
