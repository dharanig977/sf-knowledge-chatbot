"""
base.py - the "contract" every vector store must follow.

Think of it like an SAP interface definition: HANA and Postgres implement
the same methods, so the RAG code can call store.search(...) without caring
which database is underneath. That is what makes the database switchable.

Two tables are used in BOTH databases:

  KB_ARTICLES  - one row per article (full text + metadata). Feeds the portal.
  KB_CHUNKS    - one row per chunk (a ~1000 character piece of an article)
                 plus its EMBEDDING (768 numbers). Feeds the chatbot search.
"""
from abc import ABC, abstractmethod
from typing import Optional


class VectorStore(ABC):
    name: str = "base"

    @abstractmethod
    def create_schema(self, reset: bool = False) -> None:
        """Create the two tables (drop them first if reset=True)."""

    @abstractmethod
    def upsert_article(self, article: dict) -> None:
        """Insert or replace one article row in KB_ARTICLES."""

    @abstractmethod
    def insert_chunks(self, chunks: list[dict]) -> None:
        """Insert chunk rows (each has 'embedding': list[float]) into KB_CHUNKS."""

    @abstractmethod
    def search(self, query_vector: list[float], k: int, directory: Optional[str] = None) -> list[dict]:
        """Return the k chunks most similar to query_vector, best first.
        Each result: chunk_id, article_id, title, directory, content, score (0..1)."""

    @abstractmethod
    def list_articles(self, directory: Optional[str] = None) -> list[dict]:
        """Article metadata (no body) for the portal list view."""

    @abstractmethod
    def get_article(self, article_id: str) -> Optional[dict]:
        """One full article including body."""

    @abstractmethod
    def stats(self) -> dict:
        """Row counts, used by /api/health and check_setup.py."""

    def close(self) -> None:
        pass
