"""Pytest fixtures."""

import os
import tempfile
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.deps import get_db
from app.config import settings
from app.database import Base
from app.main import app
from app.models import Activity, Building, Organization, PhoneNumber


# Create a temporary file for test database
_test_db_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
_test_db_path = _test_db_file.name
_test_db_file.close()


def cleanup_test_db():
    """Remove the temporary test database file."""
    if os.path.exists(_test_db_path):
        os.unlink(_test_db_path)


# Register cleanup function to run when Python exits
import atexit
atexit.register(cleanup_test_db)


# Create test database engine using a temporary file
# This ensures all connections see the same database
test_engine = create_engine(
    f"sqlite:///{_test_db_path}",
    connect_args={"check_same_thread": False},
    echo=False,
)

TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Create database tables before each test and clean up after."""
    Base.metadata.create_all(bind=test_engine)
    yield
    # Clean up data but keep tables for next test
    from sqlalchemy import text
    with test_engine.connect() as conn:
        # Delete in reverse order to respect foreign key constraints
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(text(f"DELETE FROM {table.name}"))
        conn.commit()


@pytest.fixture(scope="function")
def db_session() -> Session:
    """Create a test database session."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client(db_session: Session) -> TestClient:
    """Return test client for the FastAPI app with database override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def api_key() -> str:
    """Return the API key for testing."""
    return settings.api_key


@pytest.fixture
def test_building(db_session: Session) -> Building:
    """Create a test building."""
    building = Building(
        address="Test Street 1",
        latitude=55.7558,
        longitude=37.6173,
    )
    db_session.add(building)
    db_session.commit()
    db_session.refresh(building)
    return building


@pytest.fixture
def test_buildings(db_session: Session) -> list[Building]:
    """Create multiple test buildings."""
    buildings = [
        Building(address="Building 1", latitude=55.7558, longitude=37.6173),
        Building(address="Building 2", latitude=55.7600, longitude=37.6200),
        Building(address="Building 3", latitude=55.7500, longitude=37.6100),
    ]
    for building in buildings:
        db_session.add(building)
    db_session.commit()
    for building in buildings:
        db_session.refresh(building)
    return buildings


@pytest.fixture
def test_activity(db_session: Session) -> Activity:
    """Create a test activity."""
    activity = Activity(name="Test Activity", parent_id=None)
    db_session.add(activity)
    db_session.commit()
    db_session.refresh(activity)
    return activity


@pytest.fixture
def test_activities_tree(db_session: Session) -> list[Activity]:
    """Create a test activity tree."""
    # Root activity
    root = Activity(name="Root Activity", parent_id=None)
    db_session.add(root)
    db_session.commit()
    db_session.refresh(root)

    # Child activities
    child1 = Activity(name="Child Activity 1", parent_id=root.id)
    child2 = Activity(name="Child Activity 2", parent_id=root.id)
    db_session.add_all([child1, child2])
    db_session.commit()
    db_session.refresh(child1)
    db_session.refresh(child2)

    return [root, child1, child2]


@pytest.fixture
def test_organization(db_session: Session, test_building: Building, test_activity: Activity) -> Organization:
    """Create a test organization."""
    org = Organization(
        name="Test Organization",
        building_id=test_building.id,
    )
    org.activities.append(test_activity)
    db_session.add(org)
    db_session.commit()
    db_session.refresh(org)
    return org


@pytest.fixture
def test_organizations(
    db_session: Session, test_buildings: list[Building], test_activities_tree: list[Activity]
) -> list[Organization]:
    """Create multiple test organizations."""
    orgs = [
        Organization(name="Organization A", building_id=test_buildings[0].id),
        Organization(name="Organization B", building_id=test_buildings[1].id),
        Organization(name="Organization C", building_id=test_buildings[0].id),
    ]
    # Assign activities
    orgs[0].activities.append(test_activities_tree[0])
    orgs[1].activities.append(test_activities_tree[1])
    orgs[2].activities.append(test_activities_tree[0])
    orgs[2].activities.append(test_activities_tree[1])

    for org in orgs:
        db_session.add(org)
    db_session.commit()
    for org in orgs:
        db_session.refresh(org)
    return orgs
