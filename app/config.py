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

    # ---- The LLM (the "brain" that writes answers) ----
    #   groq   = Llama 3.1 hosted by Groq (free API key, nothing to install)  <- default
    #   ollama = Llama 3.1 running on your own computer
    llm_provider: str = "groq"
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"   # or llama-3.3-70b-versatile (smarter, lower daily limit)
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "llama3.1:8b"             # model name when llm_provider=ollama
    llm_temperature: float = 0.1               # low = factual, high = creative

    # ---- Embeddings (turn text into 768 numbers for meaning-based search) ----
    #   fastembed = runs INSIDE the app, free, no key (downloads a 130 MB model once)  <- default
    #   ollama    = nomic-embed-text in Ollama on your computer
    embedding_provider: str = "fastembed"
    fastembed_model: str = "nomic-ai/nomic-embed-text-v1.5-Q"
    embedding_model: str = "nomic-embed-text"  # model name when embedding_provider=ollama
    embedding_dim: int = 768                   # both nomic options give 768 numbers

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

    # ---- PostgreSQL + pgvector (Neon / Supabase in the cloud, or local Docker) ----
    # One connection string from Neon or Supabase, e.g.
    # postgresql://user:password@ep-xxx.eu-central-1.aws.neon.tech/neondb?sslmode=require
    # If set, it wins over the PG_* values below.
    database_url: str = ""
    pg_host: str = "localhost"
    pg_port: int = 5432
    pg_user: str = "sfbot"
    pg_password: str = "sfbot"
    pg_database: str = "sfknowledge"

    # ---- Load the 50 articles automatically on start-up if the database is empty ----
    auto_ingest: bool = True

    # ---- Where the 50 articles live ----
    kb_dir: Path = PROJECT_ROOT / "knowledge_base"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
