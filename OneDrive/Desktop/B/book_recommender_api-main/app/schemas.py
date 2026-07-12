"""
schemas.py
----------
Pydantic models define the SHAPE of data going in and out of the API
over HTTP (JSON). This is different from models.py (the DB table).

Why separate them?
- The DB model might have fields you never want to expose (e.g. internal flags)
- The API might accept fields on creation that aren't stored directly
- Pydantic automatically validates incoming data and gives clean errors,
  e.g. if someone sends "id": "abc" instead of a number, they get a
  422 error instead of your code crashing.
"""

from pydantic import BaseModel


class BookBase(BaseModel):
    title: str
    author: str
    genre: str
    description: str


class BookCreate(BookBase):
    """Used when a client POSTs a new book. No 'id' field -
    the database assigns that automatically."""
    pass


class BookOut(BookBase):
    """Used when we SEND a book back to the client. Includes 'id'."""
    id: int

    class Config:
        from_attributes = True  # lets Pydantic read directly from SQLAlchemy objects


class RecommendationOut(BaseModel):
    book: BookOut
    similarity_score: float
