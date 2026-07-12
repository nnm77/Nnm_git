"""
test_recommendations.py
------------------------
End-to-end tests for GET /books/{id}/recommendations, going through
the real HTTP layer (unlike test_recommender.py, which tested the
BookRecommender class directly). Together these two files cover both
"is the ML logic correct" and "is it wired up to the API correctly".
"""


def test_recommendations_for_existing_book_returns_200(client):
    response = client.get("/books/1/recommendations")

    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 5  # default top_n is 5
    for recommendation in data:
        assert "book" in recommendation
        assert "similarity_score" in recommendation


def test_recommendations_never_include_the_book_itself(client):
    response = client.get("/books/1/recommendations")

    returned_ids = [rec["book"]["id"] for rec in response.json()]
    assert 1 not in returned_ids


def test_recommendations_respect_custom_top_n(client):
    response = client.get("/books/1/recommendations?top_n=3")

    assert response.status_code == 200
    assert len(response.json()) <= 3


def test_recommendations_for_unknown_book_returns_404(client):
    response = client.get("/books/99999/recommendations")

    assert response.status_code == 404


def test_newly_created_book_can_appear_in_recommendations(client):
    payload = {
        "title": "Advanced Neural Network Training",
        "author": "Test Author",
        "genre": "Machine Learning",
        "description": "advanced techniques for training deep neural networks with backpropagation",
    }
    create_response = client.post("/books", json=payload)
    new_book_id = create_response.json()["id"]

    # Ask for recommendations against book 1 (also Machine Learning genre
    # in the seed data), with a high top_n so the new book has a chance
    # to show up if it's textually similar enough.
    response = client.get("/books/1/recommendations?top_n=30")

    recommended_ids = [rec["book"]["id"] for rec in response.json()]
    assert new_book_id in recommended_ids
