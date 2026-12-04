"""
config.py - ONE place for every setting in the project.

WHAT:  Reads values from the `.env` file (or real environment variables).
WHY:   So you can switch database (HANA <-> Postgres) or model without
       touching any Python code. Change .env, restart, done.
WHERE: Imported by every other module:  `from app.config import settings`
"""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    # ---- Which vector database to use: "hana" or "postgres" ----
    vector_db: str = "postgres"

    # ---- Ollama (runs the AI models on your own computer) ----
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "llama3.1:8b"            # the "brain" that writes answers
    embedding_model: str = "nomic-embed-text"  # turns text into numbers (vectors)
    embedding_dim: int = 768                   # nomic-embed-text always gives 768 numbers
    llm_temperature: float = 0.1               # low = factual, high = creative

    # ---- RAG tuning knobs ----
    chunk_size: int = 1000      # characters per chunk
    chunk_overlap: int = 150    # characters shared between neighbouring chunks
    top_k: int = 4              # how many chunks to give the LLM per question
    min_score: float = 0.40     # ignore chunks less similar than this (0..1)
    memory_turns: int = 6       # how many past Q&A pairs the bot remembers

    # ---- SAP HANA Cloud ----
    hana_host: str = ""
    hana_port: int = 443
    hana_user: str = ""
    hana_password: str = ""
    hana_schema: str = ""       # leave empty to use the user's own schema

    # ---- PostgreSQL + pgvector (fallback) ----
    pg_host: str = "localhost"
    pg_port: int = 5432
    pg_user: str = "sfbot"
    pg_password: str = "sfbot"
    pg_database: str = "sfknowledge"

    # ---- Where the 50 articles live ----
    kb_dir: Path = PROJECT_ROOT / "knowledge_base"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
