# Task 2: User Authentication & Role-Based Access Control (RBAC)

## Project Overview
A secure REST API built using FastAPI that provides user registration, login, JWT authentication, password hashing, and role-based access control.

## Technologies Used
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- JWT (python-jose)
- Passlib and bcrypt
- OAuth2 Password Bearer

## Features
- User registration
- Secure password hashing
- User login with JWT access tokens
- Protected user profile endpoint
- Admin-only dashboard
- SQLite database storage
- Automatic API documentation using Swagger UI

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| POST | `/register` | Register a user |
| POST | `/login` | Login and receive JWT |
| GET | `/users/me` | View authenticated user profile |
| GET | `/admin/dashboard` | Admin-only dashboard |

## Installation

```bash
python -m pip install -r requirements.txt
```

## Create an Admin Account

Run the following command from the Task 2 folder:

```bash
python create_admin.py

## Run the Application

```bash
uvicorn main:app --reload
```

Open Swagger documentation at:

`http://127.0.0.1:8000/docs`

## Security
- Passwords are stored as hashes.
- JWT tokens protect authenticated endpoints.
- Admin routes require the admin role.
- Secret keys are stored in a local `.env` file and excluded from Git.

## Internship Task
Datheon Python + FastAPI Backend Development Internship – Task 2.

## Automated Testing

Run the tests using:

     bash
python -m pytest -v