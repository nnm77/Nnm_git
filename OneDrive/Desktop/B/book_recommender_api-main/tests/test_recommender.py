"""
test_recommender.py
--------------------
Unit tests for BookRecommender (app/recommender.py).

'Unit' means: no database, no HTTP, no FastAPI. We build the class
directly and feed it fake books, so if a test fails here we know
the ML logic itself is broken - not the database, not the routing.

We use SimpleNamespace instead of the real SQLAlchemy Book model
because BookRecommender.build_index() only ever reads .id, .genre,
and .description off whatever objects you give it - it doesn't
care whether they came from a database or not. That's what makes
this fast and dependency-free to test.
"""

from types import SimpleNamespace

from app.recommender import BookRecommender


def make_book(book_id, genre, description):
    return SimpleNamespace(id=book_id, genre=genre, description=description)


def test_build_index_with_no_books_leaves_matrix_empty():
    recommender = BookRecommender()
    recommender.build_index([])

    assert recommender.book_ids == []
    assert recommender.similarity_matrix is None


def test_get_similar_never_returns_the_book_itself():
    books = [
        make_book(1, "Machine Learning", "neural networks deep learning training"),
        make_book(2, "Machine Learning", "neural networks deep learning models"),
        make_book(3, "Cooking", "pasta recipes italian food"),
    ]
    recommender = BookRecommender()
    recommender.build_index(books)

    results = recommender.get_similar(1, top_n=2)
    returned_ids = [book_id for book_id, score in results]

    assert 1 not in returned_ids


def test_get_similar_ranks_textually_closer_books_higher():
    # Books 1 and 2 share almost all their vocabulary (Machine Learning
    # content), while book 3 shares none of it (Cooking content).
    # A correct recommender must rank book 2 above book 3 for book 1.
    books = [
        make_book(1, "Machine Learning", "neural networks deep learning training"),
        make_book(2, "Machine Learning", "neural networks deep learning models"),
        make_book(3, "Cooking", "pasta recipes italian food dinner"),
    ]
    recommender = BookRecommender()
    recommender.build_index(books)

    results = recommender.get_similar(1, top_n=2)
    ranked_ids = [book_id for book_id, score in results]

    assert ranked_ids[0] == 2


def test_get_similar_respects_top_n():
    books = [make_book(i, "Genre", f"description number {i} words here") for i in range(1, 6)]
    recommender = BookRecommender()
    recommender.build_index(books)

    results = recommender.get_similar(1, top_n=2)

    assert len(results) == 2


def test_get_similar_returns_scores_in_descending_order():
    books = [make_book(i, "Genre", f"description number {i} words here") for i in range(1, 6)]
    recommender = BookRecommender()
    recommender.build_index(books)

    results = recommender.get_similar(1, top_n=4)
    scores = [score for book_id, score in results]

    assert scores == sorted(scores, reverse=True)


def test_get_similar_for_unknown_book_id_returns_empty_list():
    recommender = BookRecommender()
    recommender.build_index([make_book(1, "Genre", "some description text")])

    assert recommender.get_similar(999) == []


def test_get_similar_on_unbuilt_index_returns_empty_list():
    # build_index() was never called at all - similarity_matrix is None.
    recommender = BookRecommender()

    assert recommender.get_similar(1) == []
