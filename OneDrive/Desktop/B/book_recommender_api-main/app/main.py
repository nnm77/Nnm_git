"""
main.py
-------
The entry point of the API. This file:
1. Creates the FastAPI app
2. On startup: creates DB tables, seeds them from data/books.csv if empty,
   and builds the TF-IDF recommender index
3. Defines the actual HTTP routes (endpoints)

Run with:  uvicorn app.main:app --reload
Then visit http://127.0.0.1:8000/docs for interactive API docs
(FastAPI generates this automatically from your type hints - one
of the biggest reasons it's popular).
"""

import csv
import os
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import engine, get_db, Base
from app import models, schemas
from app.recommender import recommender

app = FastAPI(
    title="Book Recommendation API",
    description="A content-based book recommender using TF-IDF + cosine similarity",
    version="1.0.0",
)


@app.on_event("startup")
def on_startup():
    # 1. Create all tables defined in models.py if they don't exist yet
    Base.metadata.create_all(bind=engine)

    db = next(get_db())
    try:
        # 2. Seed the database from CSV, but only if it's currently empty
        #    (so restarting the server doesn't duplicate data every time)
        if db.query(models.Book).count() == 0:
            csv_path = os.path.join(
                os.path.dirname(__file__), "..", "data", "books.csv"
            )
            with open(csv_path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    book = models.Book(
                        title=row["title"],
                        author=row["author"],
                        genre=row["genre"],
                        description=row["description"],
                    )
                    db.add(book)
            db.commit()

        # 3. Build the ML similarity index from whatever books are now in the DB
        all_books = db.query(models.Book).all()
        recommender.build_index(all_books)
    finally:
        db.close()


@app.get("/", tags=["Health"])
def root():
    return {"message": "Book Recommendation API is running. Visit /docs to explore."}


@app.get("/books", response_model=list[schemas.BookOut], tags=["Books"])
def list_books(db: Session = Depends(get_db)):
    """Return every book in the catalogue."""
    return db.query(models.Book).all()


@app.get("/books/{book_id}", response_model=schemas.BookOut, tags=["Books"])
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Return a single book by its ID."""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.post("/books", response_model=schemas.BookOut, status_code=201, tags=["Books"])
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    """
    Add a new book to the catalogue. After inserting it, we rebuild the
    recommender index so the new book can immediately be recommended
    (and can immediately get its own recommendations).
    """
    new_book = models.Book(**book.model_dump())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    all_books = db.query(models.Book).all()
    recommender.build_index(all_books)

    return new_book


@app.get(
    "/books/{book_id}/recommendations",
    response_model=list[schemas.RecommendationOut],
    tags=["Recommendations"],
)
def recommend_books(book_id: int, top_n: int = 5, db: Session = Depends(get_db)):
    """
    Return the top_n books most similar to the given book_id,
    based on TF-IDF + cosine similarity over genre + description.
    """
    target = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Book not found")

    similar = recommender.get_similar(book_id, top_n=top_n)

    results = []
    for similar_id, score in similar:
        book = db.query(models.Book).filter(models.Book.id == similar_id).first()
        if book:
            results.append(
                schemas.RecommendationOut(book=book, similarity_score=round(score, 4))
            )
    return results
