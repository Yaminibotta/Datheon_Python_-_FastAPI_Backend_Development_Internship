# Datheon BookStore API

## Project Overview
The Datheon BookStore API is a RESTful backend application developed using FastAPI and SQLite. It provides endpoints to manage book records, including adding, viewing, searching, updating, and deleting books.

## Technologies Used
- Python
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic
- Uvicorn
- Swagger UI

## Features
- Add new books
- View all books
- Search books by ID
- Update existing book details
- Delete books
- Validate input data
- Prevent duplicate book IDs
- Store book records persistently using SQLite

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| POST | `/books` | Add a new book |
| GET | `/books` | View all books |
| GET | `/books/{book_id}` | Search by ID |
| PUT | `/books/{book_id}` | Update a book |
| DELETE | `/books/{book_id}` | Delete a book |

## How to Run

1. Install dependencies:

   `pip install -r requirements.txt`

2. Start the server:

   `uvicorn main:app --reload`

3. Open Swagger documentation:

   `http://127.0.0.1:8000/docs`

## Database
SQLite is used to store book information persistently in `books.db`.

## Project Status
Implemented and tested locally.

## Automated Testing

Automated tests are implemented using Pytest and FastAPI TestClient.

**Run the tests:**

```bash
python -m pytest tests/test_main.py -v
```

**Test coverage includes:**
- Welcome endpoint
- Adding a book
- Retrieving all books
- Searching for a book by ID
- Updating book details
- Deleting a book
- Verifying a deleted book returns 404

**Test Results:** All 6 automated tests passed successfully.

## API Documentation

The API documentation is available through Swagger UI.

To explore and test the endpoints, open:

http://127.0.0.1:8000/docs

### Swagger UI Screenshot

![Datheon BookStore API Swagger Documentation](swagger_api.png)

**Test Results:** All 9 automated tests passed successfully.

**Test coverage includes:**
- Welcome endpoint
- Adding a book
- Retrieving all books
- Searching for a book by ID
- Updating book details
- Deleting a book
- Verifying a deleted book returns 404
- Preventing duplicate book IDs
- Rejecting invalid book prices