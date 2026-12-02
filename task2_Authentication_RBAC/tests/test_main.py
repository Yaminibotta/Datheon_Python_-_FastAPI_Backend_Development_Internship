
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db
from models import User
from auth import hash_password


# Separate in-memory database for tests
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200


def test_register_user(client):
    response = client.post(
        "/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "TestPass123!"
        }
    )
    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_login_user(client):
    client.post(
        "/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "TestPass123!"
        }
    )

    response = client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "TestPass123!"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_invalid_password(client):
    response = client.post(
        "/login",
        data={
            "username": "unknownuser",
            "password": "WrongPassword123!"
        }
    )
    assert response.status_code == 401


def test_user_cannot_access_admin(client):
    client.post(
        "/register",
        json={
            "username": "normaluser",
            "email": "normal@example.com",
            "password": "TestPass123!"
        }
    )

    login = client.post(
        "/login",
        data={
            "username": "normaluser",
            "password": "TestPass123!"
        }
    )

    token = login.json()["access_token"]

    response = client.get(
        "/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_admin_can_access_dashboard(client):
    db = TestingSessionLocal()
    admin = User(
        username="testadmin",
        email="admin@test.com",
        hashed_password=hash_password("AdminPass123!"),
        role="admin",
        is_active=True
    )
    db.add(admin)
    db.commit()
    db.close()

    login = client.post(
        "/login",
        data={
            "username": "testadmin",
            "password": "AdminPass123!"
        }
    )

    token = login.json()["access_token"]

    response = client.get(
        "/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


def test_unauthorized_profile(client):
    response = client.get("/users/me")
    assert response.status_code == 401
