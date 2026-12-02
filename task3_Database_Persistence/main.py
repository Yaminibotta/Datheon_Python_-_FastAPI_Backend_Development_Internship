
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

import models
import schemas

from database import engine, get_db, create_tables


# Create database tables when the application starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield
    await engine.dispose()


app = FastAPI(
    title="Datheon Notes API",
    description="Async REST API with SQLAlchemy and SQLite persistence",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def home():
    return {
        "message": "Welcome to Datheon Notes API",
        "database": "SQLite",
        "status": "Running"
    }


# Create a user
@app.post(
    "/users",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_user(
    user: schemas.UserCreate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.User).where(
            (models.User.username == user.username) |
            (models.User.email == user.email)
        )
    )

    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username or email already exists"
        )

    new_user = models.User(
        username=user.username,
        email=str(user.email)
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user



# View all users with their notes
@app.get("/users")
async def get_users(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.User).options(
            selectinload(models.User.notes)
        )
    )

    users = result.scalars().unique().all()

    return [
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "notes": [
                {
                    "id": note.id,
                    "title": note.title,
                    "content": note.content
                }
                for note in user.notes
            ]
        }
        for user in users
    ]



# Create a note for a user
@app.post(
    "/users/{user_id}/notes",
    response_model=schemas.NoteResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_note(
    user_id: int,
    note: schemas.NoteCreate,
    db: AsyncSession = Depends(get_db)
):
    user = await db.get(models.User, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    new_note = models.Note(
        title=note.title,
        content=note.content,
        user_id=user_id
    )

    db.add(new_note)
    await db.commit()
    await db.refresh(new_note)

    return new_note


# View all notes
@app.get(
    "/notes",
    response_model=list[schemas.NoteResponse]
)
async def get_notes(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Note)
    )

    return result.scalars().all()


# View a particular note
@app.get(
    "/notes/{note_id}",
    response_model=schemas.NoteResponse
)
async def get_note(
    note_id: int,
    db: AsyncSession = Depends(get_db)
):
    note = await db.get(models.Note, note_id)

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return note


# Update a note
@app.put(
    "/notes/{note_id}",
    response_model=schemas.NoteResponse
)
async def update_note(
    note_id: int,
    note_data: schemas.NoteUpdate,
    db: AsyncSession = Depends(get_db)
):
    note = await db.get(models.Note, note_id)

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    updates = note_data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update fields provided"
        )

    for field, value in updates.items():
        if value is None or (isinstance(value, str) and not value.strip()):
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be empty"
            )
        setattr(note, field, value)

    await db.commit()
    await db.refresh(note)

    return note


# Delete a note
@app.delete("/notes/{note_id}")
async def delete_note(
    note_id: int,
    db: AsyncSession = Depends(get_db)
):
    note = await db.get(models.Note, note_id)

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    await db.delete(note)
    await db.commit()

    return {
        "message": "Note deleted successfully"
    }
