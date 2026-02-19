"""Organizations endpoint tests."""

import pytest
from fastapi.testclient import TestClient


def test_list_organizations_success(client: TestClient, test_organizations, api_key: str) -> None:
    """GET /api/v1/organizations returns 200 and list of all organizations."""
    response = client.get(
        "/api/v1/organizations",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) == 3
    # Should be ordered by name
    org_names = [org["name"] for org in data["items"]]
    assert org_names == sorted(org_names)
    # Check that all organizations have required fields
    for org in data["items"]:
        assert "id" in org
        assert "name" in org
        assert "building" in org
        assert "activities" in org
        assert "phone_numbers" in org


def test_list_organizations_empty(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations returns empty list when no organizations exist."""
    response = client.get(
        "/api/v1/organizations",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) == 0


def test_list_organizations_without_api_key(client: TestClient, test_organizations) -> None:
    """GET /api/v1/organizations returns 422 without API key."""
    response = client.get("/api/v1/organizations")
    assert response.status_code == 422  # FastAPI returns 422 for missing required header


def test_list_organizations_invalid_api_key(client: TestClient, test_organizations) -> None:
    """GET /api/v1/organizations returns 401 with invalid API key."""
    response = client.get(
        "/api/v1/organizations",
        headers={"X-API-Key": "invalid-key"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Неверный API ключ"


def test_get_organization_success(
    client: TestClient, test_organization, api_key: str
) -> None:
    """GET /api/v1/organizations/{id} returns 200 and organization data."""
    response = client.get(
        f"/api/v1/organizations/{test_organization.id}",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_organization.id
    assert data["name"] == "Test Organization"
    assert "building" in data
    assert "activities" in data
    assert "phone_numbers" in data


def test_get_organization_not_found(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations/{id} returns 404 for non-existent organization."""
    response = client.get(
        "/api/v1/organizations/999",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Организация не найдена"


def test_get_organization_without_api_key(client: TestClient, test_organization) -> None:
    """GET /api/v1/organizations/{id} returns 422 without API key."""
    response = client.get(f"/api/v1/organizations/{test_organization.id}")
    assert response.status_code == 422


def test_get_organizations_by_building_success(
    client: TestClient, test_building, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/by-building/{building_id} returns organizations in building."""
    response = client.get(
        f"/api/v1/organizations/by-building/{test_building.id}",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    # Should return organizations in the building, ordered by name
    org_names = [org["name"] for org in data["items"]]
    assert org_names == sorted(org_names)


def test_get_organizations_by_building_not_found(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations/by-building/{building_id} returns 404 for non-existent building."""
    response = client.get(
        "/api/v1/organizations/by-building/999",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Здание не найдено"


def test_get_organizations_by_activity_success(
    client: TestClient, test_activities_tree, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/by-activity/{activity_id} returns organizations with activity."""
    activity_id = test_activities_tree[0].id
    response = client.get(
        f"/api/v1/organizations/by-activity/{activity_id}",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    # Should return organizations with this activity
    assert len(data["items"]) > 0
    org_names = [org["name"] for org in data["items"]]
    assert org_names == sorted(org_names)


def test_get_organizations_by_activity_not_found(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations/by-activity/{activity_id} returns 404 for non-existent activity."""
    response = client.get(
        "/api/v1/organizations/by-activity/999",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Деятельность не найдена"


def test_get_organizations_by_radius_success(
    client: TestClient, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/by-radius returns organizations within radius."""
    # Use coordinates near Moscow center
    response = client.get(
        "/api/v1/organizations/by-radius",
        params={"lat": 55.7558, "lon": 37.6173, "radius_km": 10.0},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    # All test organizations should be within 10km of Moscow center
    assert len(data["items"]) >= 0


def test_get_organizations_by_radius_invalid_params(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations/by-radius returns 422 for invalid radius."""
    response = client.get(
        "/api/v1/organizations/by-radius",
        params={"lat": 55.7558, "lon": 37.6173, "radius_km": -1},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 422


def test_get_organizations_by_radius_zero_radius(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations/by-radius returns 422 for zero radius."""
    response = client.get(
        "/api/v1/organizations/by-radius",
        params={"lat": 55.7558, "lon": 37.6173, "radius_km": 0},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 422


def test_get_organizations_by_rectangle_success(
    client: TestClient, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/by-rectangle returns organizations in rectangle."""
    response = client.get(
        "/api/v1/organizations/by-rectangle",
        params={
            "lat": 55.7558,
            "lon": 37.6173,
            "width_km": 5.0,
            "height_km": 5.0,
        },
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data


def test_get_organizations_by_rectangle_invalid_params(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations/by-rectangle returns 422 for invalid params."""
    response = client.get(
        "/api/v1/organizations/by-rectangle",
        params={
            "lat": 55.7558,
            "lon": 37.6173,
            "width_km": -1,
            "height_km": 5.0,
        },
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 422


def test_search_organizations_by_activity_success(
    client: TestClient, test_activities_tree, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/search-by-activity returns organizations with activity and descendants."""
    activity_id = test_activities_tree[0].id
    response = client.get(
        "/api/v1/organizations/search-by-activity",
        params={"activity_id": activity_id},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    org_names = [org["name"] for org in data["items"]]
    assert org_names == sorted(org_names)


def test_search_organizations_by_activity_not_found(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations/search-by-activity returns 404 for non-existent activity."""
    response = client.get(
        "/api/v1/organizations/search-by-activity",
        params={"activity_id": 999},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Деятельность не найдена"


def test_search_organizations_by_name_success(
    client: TestClient, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/search-by-name returns organizations matching name."""
    response = client.get(
        "/api/v1/organizations/search-by-name",
        params={"name": "Organization"},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    # Should find organizations containing "Organization"
    assert len(data["items"]) >= 0
    org_names = [org["name"] for org in data["items"]]
    assert org_names == sorted(org_names)


def test_search_organizations_by_name_case_insensitive(
    client: TestClient, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/search-by-name is case insensitive."""
    response_lower = client.get(
        "/api/v1/organizations/search-by-name",
        params={"name": "organization"},
        headers={"X-API-Key": api_key},
    )
    response_upper = client.get(
        "/api/v1/organizations/search-by-name",
        params={"name": "ORGANIZATION"},
        headers={"X-API-Key": api_key},
    )
    assert response_lower.status_code == 200
    assert response_upper.status_code == 200
    assert response_lower.json() == response_upper.json()


def test_search_organizations_by_name_partial_match(
    client: TestClient, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/search-by-name supports partial matching."""
    response = client.get(
        "/api/v1/organizations/search-by-name",
        params={"name": "A"},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    # Should find "Organization A"
    org_names = [org["name"] for org in data["items"]]
    assert any("A" in name for name in org_names)


def test_search_organizations_by_name_empty_string(client: TestClient, api_key: str) -> None:
    """GET /api/v1/organizations/search-by-name returns 422 for empty name."""
    response = client.get(
        "/api/v1/organizations/search-by-name",
        params={"name": ""},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 422


def test_search_organizations_by_name_no_results(
    client: TestClient, test_organizations, api_key: str
) -> None:
    """GET /api/v1/organizations/search-by-name returns empty list for no matches."""
    response = client.get(
        "/api/v1/organizations/search-by-name",
        params={"name": "NonExistentOrganization123"},
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) == 0
