"""
main.py - the FastAPI backend (the web server).

Online:  Hugging Face Spaces runs it for you (see Dockerfile).
Local:   uvicorn app.main:app --reload
Then open:       http://localhost:8000          (the portal)
                 http://localhost:8000/docs     (auto-generated API docs)

Endpoints:
  GET  /api/health              -> is the database + Ollama OK? how many rows?
  GET  /api/directories         -> the 10 portal directories (+ article counts)
  GET  /api/articles?directory= -> article list for one directory
  GET  /api/articles/{id}       -> one article (body as HTML)
  POST /api/chat                -> ask a question, get the full answer + sources
  POST /api/chat/stream         -> same, but streams the answer word by word
  POST /api/chat/reset          -> forget the conversation (clear chat memory)
"""
import json
from contextlib import asynccontextmanager
from typing import Optional

import httpx
import markdown
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.concurrency import iterate_in_threadpool, run_in_threadpool

from app.config import PROJECT_ROOT, settings
from app.knowledge import DIRECTORIES, DIRECTORY_NAMES
from app.rag import KnowledgeChatbot

WEB_DIR = PROJECT_ROOT / "web"
state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at start-up: connect to the DB and build the chatbot.
    bot_ = KnowledgeChatbot()
    store = bot_.store
    store.create_schema(reset=False)
    if settings.auto_ingest and store.stats()["articles"] == 0:
        # First start on an empty cloud database: load the 50 articles automatically.
        print("📥 Database is empty, loading the knowledge base (AUTO_INGEST=true)...")
        from scripts.ingest import ingest_all
        ingest_all(store, reset=False)
    state["bot"] = bot_
    print(f"✅ Connected to {store.name}: {store.stats()}")
    yield
    state["bot"].store.close()


app = FastAPI(title="SF Learning Hub - Knowledge Chatbot", version="1.0", lifespan=lifespan)


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    session_id: str = "default"
    directory: Optional[str] = None   # e.g. "Payroll" to search only that directory


class ResetRequest(BaseModel):
    session_id: str = "default"


def bot() -> KnowledgeChatbot:
    return state["bot"]


def check_directory(directory: Optional[str]) -> Optional[str]:
    if directory and directory not in DIRECTORY_NAMES:
        raise HTTPException(400, f"Unknown directory '{directory}'")
    return directory or None


@app.get("/api/health")
def health():
    llm = settings.groq_model if settings.llm_provider == "groq" else settings.llm_model
    emb = settings.fastembed_model if settings.embedding_provider == "fastembed" else settings.embedding_model
    info = {"vector_db": settings.vector_db, "llm_provider": settings.llm_provider, "llm": llm,
            "embedding_provider": settings.embedding_provider, "embedding_model": emb,
            "db": bot().store.stats()}
    if settings.llm_provider == "ollama":
        try:
            tags = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=3).json()
            info["ollama_models"] = [m["name"] for m in tags.get("models", [])]
        except Exception as exc:  # Ollama not running
            info["ollama_error"] = str(exc)
    return info


@app.get("/api/directories")
def directories():
    counts: dict[str, int] = {}
    for a in bot().store.list_articles():
        counts[a["directory"]] = counts.get(a["directory"], 0) + 1
    return [{**d, "article_count": counts.get(d["name"], 0)} for d in DIRECTORIES]


@app.get("/api/articles")
def articles(directory: Optional[str] = None):
    return bot().store.list_articles(check_directory(directory))


@app.get("/api/articles/{article_id}")
def article(article_id: str):
    a = bot().store.get_article(article_id)
    if not a:
        raise HTTPException(404, "Article not found")
    a["html"] = markdown.markdown(a.pop("body"), extensions=["tables"])
    return a


@app.post("/api/chat")
async def chat(req: ChatRequest):
    directory = check_directory(req.directory)
    # run_in_threadpool: the LLM call is slow; this keeps the server responsive.
    return await run_in_threadpool(bot().ask, req.question, req.session_id, directory)


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    directory = check_directory(req.directory)

    def events():
        try:
            for event in bot().stream(req.question, req.session_id, directory):
                yield json.dumps(event) + "\n"
        except Exception as exc:
            yield json.dumps({"type": "error", "message": str(exc)}) + "\n"

    # NDJSON = one JSON object per line; the browser reads them as they arrive.
    return StreamingResponse(iterate_in_threadpool(events()), media_type="application/x-ndjson")


@app.post("/api/chat/reset")
def chat_reset(req: ResetRequest):
    bot().reset(req.session_id)
    return {"ok": True}


# ---- serve the web UI (index.html, styles.css, app.js) ----
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")
