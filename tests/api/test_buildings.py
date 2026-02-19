"""Buildings endpoint tests."""

import pytest
from fastapi.testclient import TestClient


def test_list_buildings_success(client: TestClient, test_buildings, api_key: str) -> None:
    """GET /api/v1/buildings returns 200 and list of buildings."""
    response = client.get(
        "/api/v1/buildings",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) == 3
    assert data["items"][0]["address"] == "Building 1"
    assert data["items"][1]["address"] == "Building 2"
    assert data["items"][2]["address"] == "Building 3"


def test_list_buildings_empty(client: TestClient, api_key: str) -> None:
    """GET /api/v1/buildings returns empty list when no buildings exist."""
    response = client.get(
        "/api/v1/buildings",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) == 0


def test_list_buildings_without_api_key(client: TestClient, test_buildings) -> None:
    """GET /api/v1/buildings returns 401 without API key."""
    response = client.get("/api/v1/buildings")
    assert response.status_code == 422  # FastAPI returns 422 for missing required header


def test_list_buildings_invalid_api_key(client: TestClient, test_buildings) -> None:
    """GET /api/v1/buildings returns 401 with invalid API key."""
    response = client.get(
        "/api/v1/buildings",
        headers={"X-API-Key": "invalid-key"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Неверный API ключ"


def test_list_buildings_ordered_by_id(client: TestClient, db_session, api_key: str) -> None:
    """GET /api/v1/buildings returns buildings ordered by ID."""
    from app.models import Building

    # Create buildings in non-sequential order
    building2 = Building(address="Second", latitude=55.0, longitude=37.0)
    building1 = Building(address="First", latitude=55.0, longitude=37.0)
    building3 = Building(address="Third", latitude=55.0, longitude=37.0)

    db_session.add_all([building2, building1, building3])
    db_session.commit()

    response = client.get(
        "/api/v1/buildings",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 3
    # Should be ordered by ID
    ids = [item["id"] for item in data["items"]]
    assert ids == sorted(ids)
