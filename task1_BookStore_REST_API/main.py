
from fastapi import FastAPI, HTTPException, Depends, Path
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from typing import Annotated

import models
from database import engine, SessionLocal, Base


# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Datheon BookStore API",
    description="A REST API for managing books using SQLite",
    version="2.0.0"
)


# Pydantic Book Model
class BookSchema(BaseModel):
    id: int = Field(
        gt=0,
        description="Unique positive ID of the book"
    )

    title: str = Field(
        min_length=1,
        description="Title of the book"
    )

    author: str = Field(
        min_length=1,
        description="Author of the book"
    )

    price: float = Field(
        gt=0,
        description="Price of the book must be greater than zero"
    )

    published_year: int = Field(
        ge=1,
        description="Year in which the book was published"
    )

# Database Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 1. Home Endpoint
@app.get(
    "/",
    summary="Welcome",
    description="Welcome to the Datheon BookStore API."
)
async def home():
    return {
        "message": "Welcome to Datheon BookStore API"
    }


# 2. Add a Book
@app.post(
    "/books",
    status_code=201,
    summary="Add a new book",
    description="Add a new book to the Datheon BookStore database.",
    response_description="Book added successfully",
    responses={
        409: {
            "description": "A book with this ID already exists"
        }
    }
)
def add_book(book: BookSchema, db: Session = Depends(get_db)):

    existing_book = db.query(models.Book).filter(
        models.Book.id == book.id
    ).first()

    if existing_book:
        raise HTTPException(
            status_code=409,
            detail="Book ID already exists"
        )

    new_book = models.Book(**book.model_dump())

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return {
        "message": "Book added successfully",
        "book": new_book
    }


# 3. Get All Books
@app.get(
    "/books",
    summary="Get all books",
    description="Retrieve all books stored in the SQLite database."
)
def get_books(db: Session = Depends(get_db)):

    all_books = db.query(models.Book).all()

    return {
        "total_books": len(all_books),
        "books": all_books
    }


# 4. Get Book by ID
@app.get(
    "/books/{book_id}",
    summary="Get book by ID",
    description="Retrieve a specific book using its unique book ID.",
    responses={
        404: {
            "description": "Book not found"
        }
    }
)
def get_book(
    book_id: int = Path(gt=0, description="Book ID must be positive"),
    db: Session = Depends(get_db)
):

    book = db.query(models.Book).filter(
        models.Book.id == book_id
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return book


# 5. Update a Book
@app.put(
    "/books/{book_id}",
    summary="Update a book",
    description="Update the details of an existing book using its ID.",
    responses={
        400: {
            "description": "Book ID cannot be changed"
        },
        404: {
            "description": "Book not found"
        }
    }
)
def update_book(
    book_id: int = Path(gt=0, description="Book ID must be positive"),
    updated_book: BookSchema = ...,
    db: Session = Depends(get_db)
):

    book = db.query(models.Book).filter(
        models.Book.id == book_id
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    if updated_book.id != book_id:
        raise HTTPException(
            status_code=400,
            detail="Book ID cannot be changed"
        )

    book.title = updated_book.title
    book.author = updated_book.author
    book.price = updated_book.price
    book.published_year = updated_book.published_year

    db.commit()
    db.refresh(book)

    return {
        "message": "Book updated successfully",
        "book": book
    }


# 6. Delete a Book
@app.delete(
    "/books/{book_id}",
    summary="Delete a book",
    description="Permanently remove a book from the SQLite database using its ID.",
    responses={
        404: {
            "description": "Book not found"
        }
    }
)
def delete_book(
    book_id: Annotated[int, Path(gt=0, description="Book ID must be positive")],
    db: Session = Depends(get_db)
):

    book = db.query(models.Book).filter(
        models.Book.id == book_id
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    db.delete(book)
    db.commit()

    return {
        "message": "Book deleted successfully",
        "book": {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "price": book.price,
            "published_year": book.published_year
        }
    }
