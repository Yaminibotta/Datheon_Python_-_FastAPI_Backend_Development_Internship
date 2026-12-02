
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app, get_db
from database import Base


@pytest.fixture
def client(tmp_path):
    # Create a separate temporary test database
    test_database = tmp_path / "test_books.db"

    test_engine = create_engine(
        f"sqlite:///{test_database}",
        connect_args={"check_same_thread": False}
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to Datheon BookStore API"


def test_add_book(client):
    book = {
        "id": 10,
        "title": "Python Testing",
        "author": "Yamini",
        "price": 400,
        "published_year": 2026
    }

    response = client.post("/books", json=book)

    assert response.status_code == 201
    assert response.json()["book"]["title"] == "Python Testing"


def test_get_all_books(client):
    response = client.get("/books")

    assert response.status_code == 200
    assert response.json()["total_books"] == 0


def test_get_book_by_id(client):
    book = {
        "id": 10,
        "title": "Python Testing",
        "author": "Yamini",
        "price": 400,
        "published_year": 2026
    }

    client.post("/books", json=book)
    response = client.get("/books/10")

    assert response.status_code == 200
    assert response.json()["id"] == 10


def test_update_book(client):
    book = {
        "id": 10,
        "title": "Python Testing",
        "author": "Yamini",
        "price": 400,
        "published_year": 2026
    }

    client.post("/books", json=book)

    updated_book = {
        "id": 10,
        "title": "Advanced Python",
        "author": "Yamini",
        "price": 500,
        "published_year": 2026
    }

    response = client.put("/books/10", json=updated_book)

    assert response.status_code == 200
    assert response.json()["book"]["title"] == "Advanced Python"


def test_delete_book(client):
    book = {
        "id": 10,
        "title": "Python Testing",
        "author": "Yamini",
        "price": 400,
        "published_year": 2026
    }

    client.post("/books", json=book)

    response = client.delete("/books/10")

    assert response.status_code == 200
    assert response.json()["message"] == "Book deleted successfully"

    missing_book = client.get("/books/10")
    assert missing_book.status_code == 404

def test_duplicate_book_id(client):
    book = {
        "id": 20,
        "title": "Python Basics",
        "author": "Yamini",
        "price": 300,
        "published_year": 2026
    }

    client.post("/books", json=book)
    response = client.post("/books", json=book)

    assert response.status_code == 409


def test_invalid_book_price(client):
    book = {
        "id": 21,
        "title": "Python Basics",
        "author": "Yamini",
        "price": -100,
        "published_year": 2026
    }

    response = client.post("/books", json=book)

    assert response.status_code == 422


def test_get_missing_book(client):
    response = client.get("/books/999")

    assert response.status_code == 404