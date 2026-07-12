"""
database.py
------------
This file sets up the connection to our SQLite database.

Three things happen here:
1. `engine`   -> the actual connection to the .db file on disk
2. `SessionLocal` -> a factory that creates database "sessions"
                     (a session is like a conversation with the DB:
                     you open it, do some queries, then close it)
3. `Base`     -> a base class that all our table models will inherit from
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite database file will be created as book_recommender.db by default.
# Reading this from an environment variable (with the old value as the
# fallback) means tests can point at a completely separate database file
# by setting DATABASE_URL before the app is imported - so running the
# test suite never touches or overwrites your real development data.
# check_same_thread=False is needed because FastAPI can use multiple threads
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./book_recommender.db")

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    This is a FastAPI 'dependency'. FastAPI will call this function
    for every request that needs database access, hand the route
    a session to use, and then automatically close it afterwards
    (even if an error happens). This pattern avoids leaking connections.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
