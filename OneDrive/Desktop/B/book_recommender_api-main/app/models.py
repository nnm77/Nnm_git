"""
models.py
---------
Defines the database TABLE structure using SQLAlchemy's ORM.

Each class attribute below becomes a column in the 'books' table.
This is the Python representation of a row in the database -
NOT to be confused with schemas.py, which defines what data
looks like when it enters/leaves the API (that distinction
matters a lot in FastAPI projects, so pay attention to it).
"""

from sqlalchemy import Column, Integer, String
from app.database import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    genre = Column(String, nullable=False)
    description = Column(String, nullable=False)
