from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import Session, select, SQLModel
from typing import List

from app.database.database import get_session, engine
from app.models.book import Book, BookCreate, BookUpdate
from app.models.category import Category

# Create tables
SQLModel.metadata.create_all(engine)

app = FastAPI(
    title="Library API",
    description="A simple library management API",
    version="1.0.0"
)


@app.get("/")
def root():
    return {"message": "Welcome to the Library API"}


@app.post("/books", response_model=Book)
def create_book(book: BookCreate, session: Session = Depends(get_session)):
    """Create a new book"""
    db_book = Book(**book.model_dump())
    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@app.get("/books", response_model=List[Book])
def list_books(
    skip: int = 0,
    limit: int = 10,
    available: bool = None,
    session: Session = Depends(get_session)
):
    """List all books with optional filters"""
    query = select(Book)

    if available is not None:
        query = query.where(Book.available == available)

    return session.exec(query.offset(skip).limit(limit)).all()


# SEARCH MUST COME BEFORE /books/{book_id}
@app.get("/books/search", response_model=List[Book])
def search_books(
    author: str | None = None,
    title: str | None = None,
    session: Session = Depends(get_session)
):
    """Search books by author and/or title"""

    statement = select(Book)

    if author:
        statement = statement.where(Book.author.contains(author))

    if title:
        statement = statement.where(Book.title.contains(title))

    return session.exec(statement).all()


@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int, session: Session = Depends(get_session)):
    """Get a specific book by ID"""
    book = session.get(Book, book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@app.post("/categories", response_model=Category)
def create_category(
    name: str,
    session: Session = Depends(get_session)
):
    """Create a new category"""
    category = Category(name=name)

    session.add(category)
    session.commit()
    session.refresh(category)

    return category