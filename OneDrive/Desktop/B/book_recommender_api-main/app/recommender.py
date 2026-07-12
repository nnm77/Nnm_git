"""
recommender.py
---------------
This is the ML core of the project: a CONTENT-BASED recommender.

The idea in plain English:
    "Recommend books whose description + genre reads similarly
    to the book the user is looking at."

How it works, step by step:

1. TF-IDF (TfidfVectorizer)
   ---------------------------------
   We turn each book's (genre + description) text into a vector of
   numbers. TF-IDF gives HIGH weight to words that are frequent in
   THIS book's text but rare across all books (distinctive words),
   and LOW weight to common words like "the", "guide", "book".
   Example: "reinforcement" would score high for the RL book,
   but "guide" would score low since many books use that word.

2. Cosine similarity
   ---------------------------------
   Once every book is a vector of numbers, we measure how similar
   two books are by the ANGLE between their vectors (not the distance).
   Two vectors pointing in nearly the same direction = very similar books.
   Score ranges from 0 (unrelated) to 1 (identical text).

3. We compute a full similarity matrix ONCE when the app starts
   (or whenever a new book is added), so that answering a
   recommendation request is just a fast lookup + sort - no
   heavy computation happens on every API call.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd


class BookRecommender:
    def __init__(self):
        self.book_ids = []          # ordered list of book IDs matching matrix rows
        self.similarity_matrix = None
        self.vectorizer = TfidfVectorizer(stop_words="english")

    def build_index(self, books: list):
        """
        books: list of ORM Book objects (or anything with .id, .genre, .description)

        This (re)builds the TF-IDF matrix and similarity matrix from scratch.
        Call this at startup, and again any time a book is added.
        """
        if not books:
            self.book_ids = []
            self.similarity_matrix = None
            return

        df = pd.DataFrame(
            [{"id": b.id, "text": f"{b.genre} {b.description}"} for b in books]
        )

        self.book_ids = df["id"].tolist()

        # Turn text into TF-IDF vectors: shape = (num_books, num_unique_words)
        tfidf_matrix = self.vectorizer.fit_transform(df["text"])

        # Compute pairwise cosine similarity between every pair of books
        # Result: an NxN matrix where cell [i][j] = similarity of book i and book j
        self.similarity_matrix = cosine_similarity(tfidf_matrix)

    def get_similar(self, book_id: int, top_n: int = 5):
        """
        Returns [(book_id, similarity_score), ...] for the top_n most
        similar books to the given book_id, excluding the book itself.
        """
        if self.similarity_matrix is None or book_id not in self.book_ids:
            return []

        idx = self.book_ids.index(book_id)
        scores = list(enumerate(self.similarity_matrix[idx]))

        # Sort by similarity score, descending
        scores.sort(key=lambda x: x[1], reverse=True)

        results = []
        for i, score in scores:
            candidate_id = self.book_ids[i]
            if candidate_id == book_id:
                continue  # don't recommend the same book to itself
            results.append((candidate_id, float(score)))
            if len(results) >= top_n:
                break

        return results


# A single shared instance used across the whole app (see main.py)
recommender = BookRecommender()
