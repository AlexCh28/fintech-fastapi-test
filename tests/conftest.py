"""Pytest fixtures."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    """Return test client for the FastAPI app."""
    return TestClient(app)
