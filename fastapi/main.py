
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional

from database import Base, engine, get_db
from models import Book
from schemas import BookModel, BookListResponse


# ბაზის შექმნა და სატესტო მონაცემების დამატება
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    db = next(get_db())
    try:
        if not db.scalar(select(Book.id).limit(1)):
            books = [
                Book(
                    title="ვეფხისტყაოსანი",
                    author="შოთა რუსთაველი",
                    pages=300,
                    is_available=True
                ),
                Book(
                    title="დათა თუთაშხია",
                    author="ჭაბუა ამირეჯიბი",
                    pages=850,
                    is_available=True
                ),
                Book(
                    title="ჯაყოს ხიზნები",
                    author="მიხეილ ჯავახიშვილი",
                    pages=250,
                    is_available=False
                ),
                Book(
                    title="დიდოსტატის მარჯვენა",
                    author="კონსტანტინე გამსახურდია",
                    pages=400,
                    is_available=True
                )
            ]

            db.add_all(books)
            db.commit()
    finally:
        db.close()

    yield


app = FastAPI(
    title="Book Catalog API",
    description="API for managing and viewing books",
    version="1.0.0",
    lifespan=lifespan
)


# GET /books - ყველა წიგნის წამოღება
@app.get("/books", response_model=BookListResponse)
def get_books(
    available: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    stmt = select(Book)

    # ხელმისაწვდომობის ფილტრი
    if available is not None:
        stmt = stmt.where(Book.is_available == available)

    books = db.scalars(stmt).all()

    return {"books": books}


# GET /books/{book_id} - კონკრეტული წიგნის წამოღება
@app.get("/books/{book_id}", response_model=BookModel)
def get_book(
    book_id: int,
    db: Session = Depends(get_db)
):
    stmt = select(Book).where(Book.id == book_id)

    book = db.scalar(stmt)

    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return book
