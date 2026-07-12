"""
conftest.py
------------
pytest automatically discovers this file and makes its fixtures
available to every test in the `tests/` folder, without needing
to import anything.

The big idea: tests should never touch your real book_recommender.db
file, and every test should start from a clean, predictable database
(30 seeded books, nothing else) - otherwise a test that runs first
could leave data behind that makes a *later* test pass or fail for
the wrong reason ("test pollution").

IMPORTANT: the DATABASE_URL environment variable must be set BEFORE
`app.main` (and therefore `app.database`) gets imported anywhere,
because database.py reads it once, at import time, to create the
SQLAlchemy engine. That's why this line is the very first thing in
this file, above every other import.
"""

import os

os.environ["DATABASE_URL"] = "sqlite:///./test_book_recommender.db"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture
def reset_db():
    """
    Runs before each test that asks for it: wipes every table and
    recreates them empty. The app's startup logic (see main.py's
    on_startup) will then reseed the 30 books from data/books.csv,
    since it only seeds when the books table is empty.
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(reset_db):
    """
    A TestClient that talks to your FastAPI app in-process (no real
    network calls). Using it as a context manager (`with TestClient(app)`)
    makes FastAPI actually run the startup event, which seeds the
    30 books - so every test that uses `client` starts with that
    known, predictable dataset already loaded.
    """
    with TestClient(app) as test_client:
        yield test_client
