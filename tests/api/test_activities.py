"""Activities endpoint tests."""

import pytest
from fastapi.testclient import TestClient


def test_list_activities_success(
    client: TestClient, test_activities_tree, api_key: str
) -> None:
    """GET /api/v1/activities returns 200 and tree structure of activities."""
    response = client.get(
        "/api/v1/activities",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    # Should return root activities only (tree structure)
    assert len(data["items"]) > 0
    # Check that root activity has children
    root_activity = data["items"][0]
    assert "children" in root_activity
    assert len(root_activity["children"]) > 0


def test_list_activities_empty(client: TestClient, api_key: str) -> None:
    """GET /api/v1/activities returns empty list when no activities exist."""
    response = client.get(
        "/api/v1/activities",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) == 0


def test_list_activities_without_api_key(client: TestClient, test_activities_tree) -> None:
    """GET /api/v1/activities returns 422 without API key."""
    response = client.get("/api/v1/activities")
    assert response.status_code == 422


def test_list_activities_invalid_api_key(client: TestClient, test_activities_tree) -> None:
    """GET /api/v1/activities returns 401 with invalid API key."""
    response = client.get(
        "/api/v1/activities",
        headers={"X-API-Key": "invalid-key"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Неверный API ключ"


def test_list_activities_tree_structure(
    client: TestClient, db_session, api_key: str
) -> None:
    """GET /api/v1/activities returns proper tree structure."""
    from app.models import Activity

    # Create a tree: Root -> Child1, Child2 -> Grandchild
    root = Activity(name="Root", parent_id=None)
    db_session.add(root)
    db_session.commit()
    db_session.refresh(root)

    child1 = Activity(name="Child1", parent_id=root.id)
    child2 = Activity(name="Child2", parent_id=root.id)
    db_session.add_all([child1, child2])
    db_session.commit()
    db_session.refresh(child1)
    db_session.refresh(child2)

    grandchild = Activity(name="Grandchild", parent_id=child1.id)
    db_session.add(grandchild)
    db_session.commit()

    response = client.get(
        "/api/v1/activities",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1  # Only root

    root_data = data["items"][0]
    assert root_data["name"] == "Root"
    assert root_data["parent_id"] is None
    assert len(root_data["children"]) == 2  # Child1 and Child2

    # Find Child1
    child1_data = next(c for c in root_data["children"] if c["name"] == "Child1")
    assert child1_data["parent_id"] == root.id
    assert len(child1_data["children"]) == 1  # Grandchild

    grandchild_data = child1_data["children"][0]
    assert grandchild_data["name"] == "Grandchild"
    assert grandchild_data["parent_id"] == child1.id


def test_list_activities_multiple_roots(
    client: TestClient, db_session, api_key: str
) -> None:
    """GET /api/v1/activities returns all root activities."""
    from app.models import Activity

    root1 = Activity(name="Root1", parent_id=None)
    root2 = Activity(name="Root2", parent_id=None)
    db_session.add_all([root1, root2])
    db_session.commit()

    response = client.get(
        "/api/v1/activities",
        headers={"X-API-Key": api_key},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    root_names = [item["name"] for item in data["items"]]
    assert "Root1" in root_names
    assert "Root2" in root_names
