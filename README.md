# SF Knowledge Chatbot 🤖📚

An AI assistant that answers employee questions from an organization's **internal knowledge base**, inside a mock **SAP SuccessFactors-style portal** called *SF Learning Hub*.

It uses **RAG (Retrieval-Augmented Generation)** with **LangChain**, an **open-source LLM (Llama 3.1 8B)** running locally through **Ollama**, and stores the articles and their vectors in **SAP HANA Cloud's vector engine**, with **PostgreSQL + pgvector** as a switchable fallback.

> All company names, people and policies in this repo are **fictional** (the company is "Nimbus Peak Industries"). Nothing here is SAP's branding or any real organization's data.

![Flow](docs/flow.svg)

---

## ✨ Features

- **Portal UI**: shell bar, 10 directories, 50 articles, search, and a chat widget
- **Grounded answers**: the bot only answers from the knowledge base and says so when it can't
- **Citations**: every answer links to the source articles (`[KB-PAY-001]`), with match scores
- **Directory filter**: search everything, or only one directory, such as *Payroll*
- **Chat memory**: follow-up questions like *"what about after 8 years?"* just work
- **Streaming**: the answer appears word by word, like ChatGPT
- **Switchable database**: `VECTOR_DB=hana` or `VECTOR_DB=postgres` in `.env`
- **100% local AI**: no data leaves your machine; no API keys, no cost

## 🏗️ Architecture

```
 Browser (web/)                FastAPI (app/main.py)                Ollama (local)
 ┌──────────────┐  question   ┌─────────────────────────┐  embed   ┌──────────────────┐
 │ SF Learning  │ ──────────► │ RAG chain (app/rag.py)  │ ───────► │ nomic-embed-text │
 │ Hub portal + │             │ 1. rewrite follow-up    │          └──────────────────┘
 │ chat widget  │ ◄────────── │ 2. retrieve top chunks  │  prompt  ┌──────────────────┐
 └──────────────┘  answer +   │ 3. prompt + generate    │ ───────► │ Llama 3.1 8B     │
                   sources    └───────────┬─────────────┘          └──────────────────┘
                                          │ similarity search
                              ┌───────────▼─────────────┐
                              │ SAP HANA Cloud          │  KB_ARTICLES (NCLOB body + metadata)
                              │   or PostgreSQL+pgvector│  KB_CHUNKS   (text + REAL_VECTOR(768))
                              └─────────────────────────┘
```

| Layer | Technology | Where |
|---|---|---|
| LLM (writes answers) | Llama 3.1 8B via Ollama | `app/rag.py` → `get_llm()` |
| Embeddings (text → 768 numbers) | nomic-embed-text via Ollama | `app/rag.py` → `get_embeddings()` |
| RAG orchestration | LangChain (retriever, prompts, LCEL chains, chat memory) | `app/rag.py` |
| Vector DB (main) | SAP HANA Cloud: `REAL_VECTOR`, `COSINE_SIMILARITY`, `NCLOB` | `app/db/hana_store.py` |
| Vector DB (fallback) | PostgreSQL 16 + pgvector (Docker) | `app/db/postgres_store.py`, `docker-compose.yml` |
| Backend API | FastAPI + Uvicorn | `app/main.py` |
| Frontend | Plain HTML/CSS/JS | `web/` |
| Knowledge base | 50 Markdown articles with YAML front matter | `knowledge_base/` |
| Loader | Split, embed, store | `scripts/ingest.py` |

## 🚀 Quick start

> New to all this? Follow **[TUTORIAL.md](TUTORIAL.md)**. It explains every step, with Windows and Mac commands and expected output.

```bash
# 1. Models
ollama pull llama3.1:8b
ollama pull nomic-embed-text

# 2. Python environment
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Settings
cp .env.example .env                 # Windows: copy .env.example .env

# 4. Database (Postgres fallback; for HANA see docs/HANA_SETUP.md)
docker compose up -d

# 5. Check, load, run
python -m scripts.check_setup
python -m scripts.ingest
uvicorn app.main:app --reload        # open http://localhost:8000
```

## 📁 Project structure

```
sf-knowledge-chatbot/
├── app/
│   ├── config.py            # all settings, read from .env
│   ├── knowledge.py         # 10 directories + Markdown article loader
│   ├── rag.py               # the RAG chatbot (LangChain + Ollama)
│   ├── main.py              # FastAPI backend (REST API + serves the UI)
│   └── db/
│       ├── base.py          # the VectorStore "contract"
│       ├── hana_store.py    # SAP HANA Cloud implementation
│       └── postgres_store.py# PostgreSQL + pgvector implementation
├── knowledge_base/          # 50 articles in 10 directory folders
├── scripts/
│   ├── check_setup.py       # "is everything ready?"
│   ├── ingest.py            # load articles into the vector DB
│   └── ask.py               # chat from the terminal
├── web/                     # portal UI (index.html, styles.css, app.js)
├── tests/                   # offline tests (pytest)
├── docs/                    # HANA setup, glossary, diagram
├── docker-compose.yml       # local Postgres + pgvector
├── TUTORIAL.md              # step-by-step learning guide
└── DEMO_SCRIPT.md           # 10-minute demo plan
```

## 🔌 API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | DB row counts, Ollama models |
| GET | `/api/directories` | 10 directories with article counts |
| GET | `/api/articles?directory=Payroll` | article list |
| GET | `/api/articles/KB-PAY-001` | one article (HTML) |
| POST | `/api/chat` | `{"question", "session_id", "directory"}` → answer + sources |
| POST | `/api/chat/stream` | same, streamed as NDJSON |
| POST | `/api/chat/reset` | clear chat memory |

Interactive docs: http://localhost:8000/docs

## 🛣️ Roadmap

This demo uses **RAG without fine-tuning**: the model reads the right articles at question time, so updating knowledge is as easy as editing a Markdown file and re-running `ingest`. Next steps:

1. **Hybrid search**: combine vector search with keyword search (HANA full-text index or Postgres `tsvector`), so exact terms like "W-2" or "KB-PAY-004" are never missed.
2. **Re-ranking**: retrieve 20 chunks, then let a cross-encoder model (for example `bge-reranker`) pick the best 4. Higher accuracy for little cost.
3. **Agentic RAG with LangGraph**: an agent that decides *how* to answer: search again with a better query, look up live employee data (leave balance from SuccessFactors APIs), or open an HR ticket.
4. **Fine-tuning (LoRA)**: teach the model the company's tone and terminology. Use it *with* RAG, not instead of it: fine-tuning teaches style, RAG supplies facts.
5. **Production hardening**: SSO login, role-based access per directory, persistent chat memory (HANA table or Redis), evaluation set with RAGAS, monitoring with LangSmith or Langfuse, deployment on SAP BTP (Cloud Foundry or Kyma) with SAP AI Core / Generative AI Hub.

## 🧪 Tests

```bash
pip install pytest
pytest -q
```

## 📄 License

MIT. Use it, learn from it, build on it.
