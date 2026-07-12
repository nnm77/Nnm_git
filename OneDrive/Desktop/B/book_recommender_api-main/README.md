# Book Recommendation API

A FastAPI backend that recommends similar books using **content-based filtering**:
TF-IDF vectorization + cosine similarity over each book's genre and description.

## How it works

1. Books are stored in a SQLite database (seeded from `data/books.csv` on first run).
2. On startup, every book's `genre + description` text is converted into a
   TF-IDF vector — a list of numbers where distinctive words get more weight
   than common ones.
3. Cosine similarity is computed between every pair of books, producing a
   similarity score (0 to 1) for each pair.
4. When you ask for recommendations for a book, the API returns the books
   with the highest similarity score to it.

This is called **content-based filtering** because it recommends based on
the *content* of items, as opposed to *collaborative filtering*, which
recommends based on what similar *users* liked (that needs user rating data,
which this project doesn't have — a good "next feature" to mention in interviews).

## Setup

```bash
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open **http://127.0.0.1:8000/docs** — FastAPI auto-generates an
interactive UI where you can try every endpoint directly in the browser.

## Running tests

```bash
pip install -r requirements-dev.txt
pytest
```

Tests run against a separate SQLite file (`test_book_recommender.db`),
never your real development database. Coverage includes:
- `tests/test_recommender.py` - unit tests on the TF-IDF/cosine-similarity
  logic directly (no DB, no HTTP)
- `tests/test_books.py` - the `/books` CRUD endpoints
- `tests/test_recommendations.py` - the `/books/{id}/recommendations`
  endpoint end-to-end

## Running with Docker

```bash
docker build -t book-recommender-api .
docker run -p 8000:8000 book-recommender-api
```

Then visit http://127.0.0.1:8000/docs as usual.

## Endpoints

| Method | Path                              | Description                          |
|--------|-----------------------------------|---------------------------------------|
| GET    | `/books`                          | List all books                        |
| GET    | `/books/{id}`                     | Get one book by ID                    |
| POST   | `/books`                          | Add a new book                        |
| GET    | `/books/{id}/recommendations`     | Get top N similar books (`?top_n=5`)  |

## Project structure

```
book-recommender-api/
├── app/
│   ├── main.py         # FastAPI routes + startup logic
│   ├── database.py     # SQLAlchemy engine/session setup
│   ├── models.py        # DB table definition (Book)
│   ├── schemas.py       # Pydantic request/response shapes
│   └── recommender.py   # TF-IDF + cosine similarity engine
├── data/
│   └── books.csv         # Seed dataset (30 books)
└── requirements.txt
```

## Things to try next (good talking points for interviews)

- **Swap in a real dataset**: the Book-Crossing or Goodreads datasets have
  thousands of real books with ratings — same code, richer data.
- **Add collaborative filtering**: if you had user ratings, you could build
  a second recommender based on "users who liked X also liked Y" and compare
  the two approaches.
- **Cache the similarity matrix to disk** instead of rebuilding at every
  startup, once the dataset gets large.
- **Add pagination** to `/books` once the catalogue grows past a page.
