# Task 3: Database Persistence with SQLAlchemy & SQLite

## Project Overview
An asynchronous REST API built using FastAPI, SQLAlchemy, and SQLite. It demonstrates persistent database storage and a one-to-many relationship between users and notes.

## Technologies Used
- Python
- FastAPI
- SQLAlchemy
- SQLite
- aiosqlite
- Pydantic
- Uvicorn
- Pytest

## Features
- Asynchronous database sessions
- Create and view users
- Create, view, update, and delete notes
- One-to-many User-to-Notes relationship
- Pydantic request and response validation
- Persistent SQLite database storage
- Automatic Swagger API documentation
- Automated tests (8 tests passed)

## Run the Application

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the server:

```bash
python -m uvicorn main:app --reload
```

Open Swagger UI:

http://127.0.0.1:8000/docs

## Database
The application creates a local SQLite database named `notes.db`. User and note records remain stored after the server restarts.

## Run Tests

```bash
python -m pytest -v
```

## Internship
Datheon Python + FastAPI Backend Development Internship – Task 3.

## Author

**Botta Yamini**

Python + FastAPI Backend Development Intern