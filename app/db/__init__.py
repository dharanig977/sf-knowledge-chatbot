"""
app/db - the database layer.

Two interchangeable "vector stores" live here:
  * hana_store.py      -> SAP HANA Cloud (REAL_VECTOR + COSINE_SIMILARITY)
  * postgres_store.py  -> PostgreSQL + pgvector (vector + <=> operator)

Both follow the same contract defined in base.py, so the rest of the app
never needs to know which one is running. get_store() picks one based on
VECTOR_DB in your .env file.
"""
from app.config import settings
from app.db.base import VectorStore


def get_store() -> VectorStore:
    choice = settings.vector_db.strip().lower()
    if choice == "hana":
        from app.db.hana_store import HanaStore
        return HanaStore()
    if choice in ("postgres", "postgresql", "pg"):
        from app.db.postgres_store import PostgresStore
        return PostgresStore()
    raise ValueError(f"Unknown VECTOR_DB '{settings.vector_db}'. Use 'hana' or 'postgres'.")
