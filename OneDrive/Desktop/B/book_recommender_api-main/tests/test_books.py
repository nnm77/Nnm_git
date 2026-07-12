"""
test_books.py
-------------
Tests for the /books endpoints (list, get by id, create).

These use the `client` fixture from conftest.py, which gives us a
FastAPI TestClient wired to a fresh, seeded test database for every
single test function.
"""


def test_list_books_returns_all_seeded_books(client):
    response = client.get("/books")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 30  # data/books.csv has 30 rows
    assert "title" in data[0]
    assert "id" in data[0]


def test_get_book_by_id_returns_that_book(client):
    response = client.get("/books/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_get_book_with_unknown_id_returns_404(client):
    response = client.get("/books/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Book not found"


def test_create_book_returns_201_and_the_created_book(client):
    payload = {
        "title": "Test Driven Development",
        "author": "Kent Beck",
        "genre": "Software Engineering",
        "description": "A guide to writing automated tests before writing the code itself",
    }

    response = client.post("/books", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == payload["title"]
    assert body["author"] == payload["author"]
    assert "id" in body  # DB should have assigned an id


def test_create_book_then_appears_in_book_list(client):
    payload = {
        "title": "Refactoring",
        "author": "Martin Fowler",
        "genre": "Software Engineering",
        "description": "Techniques for improving the design of existing code safely",
    }
    client.post("/books", json=payload)

    response = client.get("/books")

    titles = [book["title"] for book in response.json()]
    assert "Refactoring" in titles
    assert len(response.json()) == 31  # 30 seeded + 1 new


def test_create_book_missing_required_field_returns_422(client):
    # No 'description' field - Pydantic should reject this with a
    # 422 validation error before it ever reaches our route logic.
    incomplete_payload = {
        "title": "Incomplete Book",
        "author": "Someone",
        "genre": "Fiction",
    }

    response = client.post("/books", json=incomplete_payload)

    assert response.status_code == 422
