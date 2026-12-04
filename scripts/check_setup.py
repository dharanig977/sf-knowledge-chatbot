"""
check_setup.py - a quick "is everything ready?" test.

Run:   python -m scripts.check_setup

Checks, in order:
  1. Python version
  2. Ollama is running and both models are downloaded
  3. Embeddings work (nomic-embed-text returns 768 numbers)
  4. The chosen database (HANA or Postgres) accepts a connection
"""
import sys

import httpx

from app.config import settings

OK, BAD = "✅", "❌"
problems = 0


def check(label: str, ok: bool, hint: str = "") -> None:
    global problems
    print(f"{OK if ok else BAD} {label}")
    if not ok:
        problems += 1
        if hint:
            print(f"     👉 {hint}")


check(f"Python {sys.version.split()[0]}", sys.version_info >= (3, 10), "Install Python 3.11 or newer")

try:
    models = [m["name"] for m in httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=5).json()["models"]]
    check(f"Ollama is running at {settings.ollama_base_url}", True)
    for wanted in (settings.llm_model, settings.embedding_model):
        found = any(m == wanted or m.split(":")[0] == wanted for m in models)
        check(f"Model '{wanted}' is downloaded", found, f"Run:  ollama pull {wanted}")
except Exception as exc:
    check("Ollama is running", False, f"Start the Ollama app (or run 'ollama serve'). Error: {exc}")

try:
    from app.rag import get_embeddings
    vec = get_embeddings().embed_query("hello")
    check(f"Embeddings work ({len(vec)} numbers per text)", len(vec) == settings.embedding_dim,
          f"Expected {settings.embedding_dim}. Check EMBEDDING_MODEL in .env")
except Exception as exc:
    check("Embeddings work", False, str(exc))

try:
    from app.db import get_store
    store = get_store()
    store.create_schema(reset=False)
    check(f"Database '{settings.vector_db}' connected: {store.stats()}", True)
    store.close()
except Exception as exc:
    hint = ("Is Docker running? Try: docker compose up -d" if settings.vector_db.startswith("p")
            else "Is your HANA Cloud instance RUNNING (trial instances stop every night)? "
                 "Is your IP allowed? Check HANA_* in .env")
    check(f"Database '{settings.vector_db}' connected", False, f"{hint}\n     Error: {exc}")

print("\n🎉 All good! Next: python -m scripts.ingest" if problems == 0
      else f"\n⚠️  {problems} problem(s) found. Fix them and run this again.")
sys.exit(1 if problems else 0)
