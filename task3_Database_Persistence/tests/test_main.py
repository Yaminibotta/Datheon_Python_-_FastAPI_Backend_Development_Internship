
import pytest
import pytest_asyncio
from contextlib import asynccontextmanager
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db


@asynccontextmanager
async def test_lifespan(app):
    yield

app.router.lifespan_context = test_lifespan


# Create a separate in-memory database for testing
TEST_DATABASE_URL = "sqlite+aiosqlite://"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield

    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "Running"


def test_create_user(client):
    response = client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test@example.com"
        }
    )

    assert response.status_code == 201
    assert response.json()["username"] == "testuser"


def test_duplicate_user(client):
    user_data = {
        "username": "testuser",
        "email": "test@example.com"
    }

    client.post("/users", json=user_data)
    response = client.post("/users", json=user_data)

    assert response.status_code == 409


def test_create_note(client):
    user = client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test@example.com"
        }
    ).json()

    response = client.post(
        f"/users/{user['id']}/notes",
        json={
            "title": "Test Note",
            "content": "Testing database persistence"
        }
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Test Note"


def test_get_notes(client):
    response = client.get("/notes")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_update_note(client):
    user = client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test@example.com"
        }
    ).json()

    note = client.post(
        f"/users/{user['id']}/notes",
        json={
            "title": "Original Note",
            "content": "Original content"
        }
    ).json()

    response = client.put(
        f"/notes/{note['id']}",
        json={
            "title": "Updated Note",
            "content": "Updated content"
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Note"


def test_delete_note(client):
    user = client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test@example.com"
        }
    ).json()

    note = client.post(
        f"/users/{user['id']}/notes",
        json={
            "title": "Delete Me",
            "content": "Temporary note"
        }
    ).json()

    response = client.delete(f"/notes/{note['id']}")

    assert response.status_code == 200
    assert response.json()["message"] == "Note deleted successfully"


def test_note_not_found(client):
    response = client.get("/notes/9999")
    assert response.status_code == 404
