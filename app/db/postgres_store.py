"""
postgres_store.py - PostgreSQL + pgvector implementation (the FALLBACK).

WHAT:  pgvector is a free extension that adds a `vector` column type and
       the `<=>` operator (cosine distance) to PostgreSQL.
WHY:   A free, always-on cloud database (Neon or Supabase both include
       pgvector), so the demo works even if your SAP HANA Cloud trial is
       stopped or not ready. Also works with local Docker (docker compose up -d).
WHERE: Used when VECTOR_DB=postgres. Set DATABASE_URL to your Neon/Supabase
       connection string (or the PG_* values for local Docker).
"""
from typing import Optional

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row

from app.config import settings
from app.db.base import VectorStore


class PostgresStore(VectorStore):
    name = "postgres"

    def __init__(self) -> None:
        common = {"autocommit": True, "row_factory": dict_row}
        if settings.database_url:
            # Cloud: Neon / Supabase give you one connection string (with sslmode=require)
            self.conn = psycopg.connect(settings.database_url, **common)
        else:
            # Local Docker: separate values that match docker-compose.yml
            self.conn = psycopg.connect(
                host=settings.pg_host, port=settings.pg_port, user=settings.pg_user,
                password=settings.pg_password, dbname=settings.pg_database, **common,
            )
        # The extension must exist before register_vector can find the type.
        self.conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(self.conn)

    # ------------------------------------------------------------------ schema
    def create_schema(self, reset: bool = False) -> None:
        dim = settings.embedding_dim
        with self.conn.cursor() as cur:
            if reset:
                cur.execute("DROP TABLE IF EXISTS kb_chunks")
                cur.execute("DROP TABLE IF EXISTS kb_articles")
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS kb_articles (
                    article_id     VARCHAR(20) PRIMARY KEY,
                    title          VARCHAR(300) NOT NULL,
                    directory      VARCHAR(100) NOT NULL,
                    directory_slug VARCHAR(50),
                    summary        VARCHAR(1000),
                    tags           VARCHAR(500),
                    owner          VARCHAR(100),
                    last_updated   DATE,
                    word_count     INTEGER,
                    body           TEXT          -- full article (like NCLOB in HANA)
                )
                """
            )
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS kb_chunks (
                    chunk_id     VARCHAR(40) PRIMARY KEY,
                    article_id   VARCHAR(20) NOT NULL REFERENCES kb_articles(article_id),
                    chunk_index  INTEGER,
                    directory    VARCHAR(100),
                    title        VARCHAR(300),
                    content      TEXT,
                    embedding    vector({dim})   -- like REAL_VECTOR({dim}) in HANA
                )
                """
            )
            # HNSW index = a "map" that makes similarity search fast.
            cur.execute(
                "CREATE INDEX IF NOT EXISTS kb_chunks_embedding_idx "
                "ON kb_chunks USING hnsw (embedding vector_cosine_ops)"
            )
            cur.execute("CREATE INDEX IF NOT EXISTS kb_chunks_dir_idx ON kb_chunks (directory)")

    # ------------------------------------------------------------------ writes
    def upsert_article(self, a: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO kb_articles (article_id, title, directory, directory_slug, summary,
                                     tags, owner, last_updated, word_count, body)
            VALUES (%(id)s, %(title)s, %(directory)s, %(directory_slug)s, %(summary)s,
                    %(tags)s, %(owner)s, %(last_updated)s, %(word_count)s, %(body)s)
            ON CONFLICT (article_id) DO UPDATE SET
                title = EXCLUDED.title, directory = EXCLUDED.directory,
                directory_slug = EXCLUDED.directory_slug, summary = EXCLUDED.summary,
                tags = EXCLUDED.tags, owner = EXCLUDED.owner,
                last_updated = EXCLUDED.last_updated, word_count = EXCLUDED.word_count,
                body = EXCLUDED.body
            """,
            a,
        )
        self.conn.execute("DELETE FROM kb_chunks WHERE article_id = %s", (a["id"],))

    def insert_chunks(self, chunks: list[dict]) -> None:
        with self.conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO kb_chunks (chunk_id, article_id, chunk_index, directory,
                                       title, content, embedding)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                [
                    (c["chunk_id"], c["article_id"], c["chunk_index"], c["directory"],
                     c["title"], c["content"], Vector(c["embedding"]))
                    for c in chunks
                ],
            )

    # ------------------------------------------------------------------ reads
    def search(self, query_vector: list[float], k: int, directory: Optional[str] = None) -> list[dict]:
        qv = Vector(query_vector)
        # <=> is cosine DISTANCE (0 = identical). 1 - distance = similarity.
        sql = """
            SELECT chunk_id, article_id, title, directory, content,
                   1 - (embedding <=> %(qv)s) AS score
            FROM kb_chunks
            {where}
            ORDER BY embedding <=> %(qv)s
            LIMIT %(k)s
        """
        where = "WHERE directory = %(dir)s" if directory else ""
        rows = self.conn.execute(sql.format(where=where), {"qv": qv, "k": k, "dir": directory}).fetchall()
        return [{**r, "score": float(r["score"])} for r in rows]

    def list_articles(self, directory: Optional[str] = None) -> list[dict]:
        sql = ("SELECT article_id, title, directory, directory_slug, summary, tags, owner, "
               "last_updated, word_count FROM kb_articles")
        params: tuple = ()
        if directory:
            sql += " WHERE directory = %s"
            params = (directory,)
        sql += " ORDER BY article_id"
        return [_clean(r) for r in self.conn.execute(sql, params).fetchall()]

    def get_article(self, article_id: str) -> Optional[dict]:
        row = self.conn.execute(
            "SELECT * FROM kb_articles WHERE article_id = %s", (article_id,)
        ).fetchone()
        return _clean(row) if row else None

    def stats(self) -> dict:
        a = self.conn.execute("SELECT COUNT(*) AS n FROM kb_articles").fetchone()["n"]
        c = self.conn.execute("SELECT COUNT(*) AS n FROM kb_chunks").fetchone()["n"]
        return {"database": self.name, "articles": a, "chunks": c}

    def close(self) -> None:
        self.conn.close()


def _clean(row: dict) -> dict:
    out = dict(row)
    if out.get("last_updated") is not None:
        out["last_updated"] = str(out["last_updated"])
    return out
