"""
check_setup.py - a quick "is everything ready?" test.

Run:   python -m scripts.check_setup

Checks, in order:
  1. Python version
  2. The LLM answers (Groq API key works, or Ollama is running)
  3. Embeddings work (768 numbers per text)
  4. The chosen database (Neon/Supabase Postgres or HANA) accepts a connection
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

# ---- 2. LLM ----
if settings.llm_provider == "ollama":
    try:
        models = [m["name"] for m in httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=5).json()["models"]]
        found = any(m == settings.llm_model or m.split(":")[0] == settings.llm_model for m in models)
        check(f"Ollama model '{settings.llm_model}' is downloaded", found, f"Run:  ollama pull {settings.llm_model}")
    except Exception as exc:
        check("Ollama is running", False, f"Start the Ollama app. Error: {exc}")
try:
    from app.rag import get_llm
    reply = get_llm().invoke("Reply with the single word: ready").content
    check(f"LLM '{settings.llm_provider}' answers: {reply.strip()[:30]!r}", True)
except Exception as exc:
    hint = ("Check GROQ_API_KEY (create one at https://console.groq.com/keys)"
            if settings.llm_provider == "groq" else "Is Ollama running?")
    check(f"LLM '{settings.llm_provider}' answers", False, f"{hint}\n     Error: {exc}")

# ---- 3. Embeddings ----
try:
    from app.rag import get_embeddings
    vec = get_embeddings().embed_query("hello")
    check(f"Embeddings '{settings.embedding_provider}' work ({len(vec)} numbers per text)",
          len(vec) == settings.embedding_dim,
          f"Expected {settings.embedding_dim}. Check EMBEDDING_* settings in .env")
except Exception as exc:
    check("Embeddings work", False, str(exc))

# ---- 4. Database ----
try:
    from app.db import get_store
    store = get_store()
    store.create_schema(reset=False)
    check(f"Database '{settings.vector_db}' connected: {store.stats()}", True)
    store.close()
except Exception as exc:
    if settings.vector_db.startswith("p"):
        hint = ("Check DATABASE_URL (copy it from Neon/Supabase, it must end with ?sslmode=require)"
                if settings.database_url else "Set DATABASE_URL, or start local Docker: docker compose up -d")
    else:
        hint = ("Is your HANA Cloud instance RUNNING (trial instances stop every night)? "
                "Are all IP addresses allowed? Check HANA_* settings")
    check(f"Database '{settings.vector_db}' connected", False, f"{hint}\n     Error: {exc}")

print("\n🎉 All good!" if problems == 0 else f"\n⚠️  {problems} problem(s) found. Fix them and run this again.")
sys.exit(1 if problems else 0)
