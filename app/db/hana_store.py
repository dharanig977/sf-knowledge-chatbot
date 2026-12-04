"""
hana_store.py - SAP HANA Cloud implementation (the MAIN database).

WHAT:  SAP HANA Cloud has a built-in "vector engine":
         * REAL_VECTOR(768)       -> a column type that stores 768 numbers
         * TO_REAL_VECTOR('[..]') -> converts text like '[0.1,0.2,...]' into a vector
         * COSINE_SIMILARITY(a,b) -> how alike two vectors are (1 = same meaning)
       The full article text is stored in an NCLOB column (large Unicode text).
WHY:   Keeps the knowledge base inside SAP's own database, next to the
       business data - exactly how a real SuccessFactors/BTP customer would do it.
WHERE: Used when VECTOR_DB=hana in .env. Driver: hdbcli (pip install hdbcli).
"""
import json
from datetime import date
from typing import Optional

from hdbcli import dbapi

from app.config import settings
from app.db.base import VectorStore

ARTICLE_COLS = ["ARTICLE_ID", "TITLE", "DIRECTORY", "DIRECTORY_SLUG", "SUMMARY",
                "TAGS", "OWNER", "LAST_UPDATED", "WORD_COUNT"]


class HanaStore(VectorStore):
    name = "hana"

    def __init__(self) -> None:
        if not settings.hana_host:
            raise RuntimeError("HANA_HOST is empty. Fill in the HANA_* values in .env")
        self.conn = dbapi.connect(
            address=settings.hana_host,
            port=settings.hana_port,
            user=settings.hana_user,
            password=settings.hana_password,
            encrypt=True,                 # HANA Cloud only accepts encrypted (TLS) connections
            sslValidateCertificate=True,
        )
        self.conn.setautocommit(True)
        if settings.hana_schema:
            self._exec(f'SET SCHEMA "{settings.hana_schema}"')

    # ------------------------------------------------------------------ helpers
    def _exec(self, sql: str, params=None):
        cur = self.conn.cursor()
        cur.execute(sql, params) if params is not None else cur.execute(sql)
        return cur

    def _table_exists(self, table: str) -> bool:
        cur = self._exec(
            "SELECT COUNT(*) FROM SYS.TABLES WHERE SCHEMA_NAME = CURRENT_SCHEMA AND TABLE_NAME = ?",
            (table,),
        )
        return cur.fetchone()[0] > 0

    @staticmethod
    def _to_vector_text(vec: list[float]) -> str:
        # HANA's TO_REAL_VECTOR expects a string like "[0.12,-0.5,...]"
        return json.dumps([float(x) for x in vec])

    @staticmethod
    def _read(value):
        # NCLOB columns come back as LOB objects; .read() gives the text.
        return value.read() if hasattr(value, "read") else value

    # ------------------------------------------------------------------ schema
    def create_schema(self, reset: bool = False) -> None:
        dim = settings.embedding_dim
        if reset:
            for t in ("KB_CHUNKS", "KB_ARTICLES"):
                if self._table_exists(t):
                    self._exec(f"DROP TABLE {t}")
        if not self._table_exists("KB_ARTICLES"):
            self._exec(
                """
                CREATE COLUMN TABLE KB_ARTICLES (
                    ARTICLE_ID     NVARCHAR(20)   PRIMARY KEY,
                    TITLE          NVARCHAR(300)  NOT NULL,
                    DIRECTORY      NVARCHAR(100)  NOT NULL,
                    DIRECTORY_SLUG NVARCHAR(50),
                    SUMMARY        NVARCHAR(1000),
                    TAGS           NVARCHAR(500),
                    OWNER          NVARCHAR(100),
                    LAST_UPDATED   DATE,
                    WORD_COUNT     INTEGER,
                    BODY           NCLOB          -- full article text
                )
                """
            )
        if not self._table_exists("KB_CHUNKS"):
            self._exec(
                f"""
                CREATE COLUMN TABLE KB_CHUNKS (
                    CHUNK_ID     NVARCHAR(40)  PRIMARY KEY,
                    ARTICLE_ID   NVARCHAR(20)  NOT NULL,
                    CHUNK_INDEX  INTEGER,
                    DIRECTORY    NVARCHAR(100),
                    TITLE        NVARCHAR(300),
                    CONTENT      NCLOB,
                    EMBEDDING    REAL_VECTOR({dim})   -- HANA vector engine column
                )
                """
            )

    # ------------------------------------------------------------------ writes
    def upsert_article(self, a: dict) -> None:
        last = a.get("last_updated")
        if isinstance(last, str):
            last = date.fromisoformat(last)
        self._exec(
            "UPSERT KB_ARTICLES (ARTICLE_ID, TITLE, DIRECTORY, DIRECTORY_SLUG, SUMMARY, TAGS, "
            "OWNER, LAST_UPDATED, WORD_COUNT, BODY) VALUES (?,?,?,?,?,?,?,?,?,?) WITH PRIMARY KEY",
            (a["id"], a["title"], a["directory"], a["directory_slug"], a["summary"],
             a["tags"], a["owner"], last, a["word_count"], a["body"]),
        )
        self._exec("DELETE FROM KB_CHUNKS WHERE ARTICLE_ID = ?", (a["id"],))

    def insert_chunks(self, chunks: list[dict]) -> None:
        cur = self.conn.cursor()
        cur.executemany(
            "INSERT INTO KB_CHUNKS (CHUNK_ID, ARTICLE_ID, CHUNK_INDEX, DIRECTORY, TITLE, CONTENT, EMBEDDING) "
            "VALUES (?, ?, ?, ?, ?, ?, TO_REAL_VECTOR(?))",
            [
                (c["chunk_id"], c["article_id"], c["chunk_index"], c["directory"],
                 c["title"], c["content"], self._to_vector_text(c["embedding"]))
                for c in chunks
            ],
        )

    # ------------------------------------------------------------------ reads
    def search(self, query_vector: list[float], k: int, directory: Optional[str] = None) -> list[dict]:
        k = int(k)  # safe to place directly in SQL because it is forced to an int
        sql = (
            f"SELECT TOP {k} CHUNK_ID, ARTICLE_ID, TITLE, DIRECTORY, CONTENT, "
            "COSINE_SIMILARITY(EMBEDDING, TO_REAL_VECTOR(?)) AS SCORE "
            "FROM KB_CHUNKS "
        )
        params: list = [self._to_vector_text(query_vector)]
        if directory:
            sql += "WHERE DIRECTORY = ? "
            params.append(directory)
        sql += "ORDER BY SCORE DESC"
        rows = self._exec(sql, params).fetchall()
        return [
            {"chunk_id": r[0], "article_id": r[1], "title": r[2], "directory": r[3],
             "content": self._read(r[4]), "score": float(r[5])}
            for r in rows
        ]

    def list_articles(self, directory: Optional[str] = None) -> list[dict]:
        sql = f"SELECT {', '.join(ARTICLE_COLS)} FROM KB_ARTICLES"
        params: list = []
        if directory:
            sql += " WHERE DIRECTORY = ?"
            params.append(directory)
        sql += " ORDER BY ARTICLE_ID"
        return [self._row(r) for r in self._exec(sql, params).fetchall()]

    def get_article(self, article_id: str) -> Optional[dict]:
        r = self._exec(
            f"SELECT {', '.join(ARTICLE_COLS)}, BODY FROM KB_ARTICLES WHERE ARTICLE_ID = ?",
            (article_id,),
        ).fetchone()
        if not r:
            return None
        out = self._row(r[:-1])
        out["body"] = self._read(r[-1])
        return out

    def _row(self, r) -> dict:
        out = {col.lower(): r[i] for i, col in enumerate(ARTICLE_COLS)}
        if out.get("last_updated") is not None:
            out["last_updated"] = str(out["last_updated"])
        return out

    def stats(self) -> dict:
        a = self._exec("SELECT COUNT(*) FROM KB_ARTICLES").fetchone()[0]
        c = self._exec("SELECT COUNT(*) FROM KB_CHUNKS").fetchone()[0]
        return {"database": self.name, "articles": a, "chunks": c}

    def close(self) -> None:
        self.conn.close()
