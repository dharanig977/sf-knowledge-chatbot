---
title: SF Knowledge Chatbot
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
license: mit
short_description: RAG chatbot over internal knowledge base articles
---

# SF Knowledge Chatbot 🤖📚

An AI assistant that answers employee questions from an organization's **internal knowledge base**, inside a mock **SAP SuccessFactors-style portal** called *SF Learning Hub*.

It uses **RAG (Retrieval-Augmented Generation)** with **LangChain** and the **open-source Llama 3.1 8B** model, and runs **fully online on free tiers**: Llama 3.1 on **Groq**, embeddings (**nomic-embed-text**) inside the app with **FastEmbed**, articles and vectors in **Neon Postgres + pgvector** (or **SAP HANA Cloud's vector engine** with one setting), hosted on **Hugging Face Spaces**. Nothing needs to be installed on your computer.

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
- **Free and online**: Groq, Neon and Hugging Face free tiers, no credit card
- **Local option**: the same code runs offline with Ollama + Docker ([docs/LOCAL_SETUP.md](docs/LOCAL_SETUP.md))
- **Auto-load**: on first start the app fills an empty database with the 50 articles by itself

## 🏗️ Architecture

```
 GitHub ──(GitHub Action on push)──► Hugging Face Space (Docker, free CPU)
                                      ┌───────────────────────────────────────┐
 Browser (web/) ── question ────────► │ FastAPI (app/main.py)                 │
   SF Learning Hub portal             │ RAG chain (app/rag.py)                │
   + chat widget  ◄── answer+sources  │  1. rewrite follow-up   ─────────────┼──► Groq API: Llama 3.1 8B
                                      │  2. embed question (FastEmbed, local) │
                                      │  3. retrieve top chunks ─────────────┼──► Neon Postgres + pgvector
                                      │  4. prompt + generate   ─────────────┼──► Groq API     (or SAP HANA Cloud)
                                      └───────────────────────────────────────┘
```

| Layer | Default (online, free) | Switch to | Where |
|---|---|---|---|
| LLM (writes answers) | Llama 3.1 8B on **Groq** | Ollama (local) | `app/rag.py` → `get_llm()` |
| Embeddings (text → 768 numbers) | nomic-embed-text v1.5 via **FastEmbed**, inside the app | Ollama (local) | `app/embeddings.py`, `get_embeddings()` |
| RAG orchestration | **LangChain** (retriever, prompts, LCEL chains, memory) | | `app/rag.py` |
| Vector DB | **Neon** Postgres + pgvector | **SAP HANA Cloud** (`REAL_VECTOR`, `COSINE_SIMILARITY`, `NCLOB`), Supabase, local Docker | `app/db/` |
| Backend API | **FastAPI** + Uvicorn | | `app/main.py` |
| Hosting | **Hugging Face Spaces** (Docker) | any Docker host, or your laptop | `Dockerfile` |
| Deploy | **GitHub Actions** → HF Space | | `.github/workflows/` |
| Knowledge base | 50 Markdown articles with YAML front matter | | `knowledge_base/` |

## 🆓 Free accounts needed

| Service | What it does here | Sign up |
|---|---|---|
| GitHub | Stores the code; pushes trigger deploys | https://github.com |
| Groq | Runs Llama 3.1 (free API key, no card) | https://console.groq.com |
| Neon | Postgres + pgvector database | https://neon.tech |
| Hugging Face | Hosts the web app (Spaces) | https://huggingface.co |
| SAP BTP trial *(optional)* | SAP HANA Cloud database | https://account.hanatrial.ondemand.com |

## 🚀 Quick start (online)

> New to all this? Follow **[TUTORIAL.md](TUTORIAL.md)**: every step explained, all in the browser.
> Then learn each concept hands-on with **[LABS.md](LABS.md)**: 14 labs (APIs, cleansing, chunking, tokens, embeddings, pgvector, RAG, LangChain, LangGraph, parameters, providers, Docker) in Google Colab.

1. Create a Groq API key, a Neon project (copy its connection string), and a Hugging Face **Docker** Space.
2. In this GitHub repo: add the secret `HF_TOKEN` (HF write token) and the variable `HF_SPACE` (`your-hf-user/sf-knowledge-chatbot`), then run the **Deploy to Hugging Face Space** action.
3. In the Space settings: add the secrets `GROQ_API_KEY` and `DATABASE_URL`.
4. Restart the Space. On first start it loads the 50 articles into Neon, then serves the portal at `https://your-hf-user-sf-knowledge-chatbot.hf.space`.

All settings are listed in [`.env.example`](.env.example).

### Run locally instead

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # fill in GROQ_API_KEY and DATABASE_URL (or switch to Ollama/Docker)
uvicorn app.main:app --reload   # http://localhost:8000
```

Fully offline with Ollama + Docker: [docs/LOCAL_SETUP.md](docs/LOCAL_SETUP.md).

## 📁 Project structure

```
sf-knowledge-chatbot/
├── app/
│   ├── config.py            # all settings, read from .env
│   ├── knowledge.py         # 10 directories + Markdown article loader
│   ├── rag.py               # the RAG chatbot (LangChain + Groq/Ollama)
│   ├── embeddings.py        # FastEmbed wrapper (embeddings inside the app)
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
├── docs/                    # HANA setup, local setup, glossary, diagram
├── Dockerfile               # how Hugging Face Spaces builds and runs the app
├── .github/workflows/       # auto-deploy to Hugging Face on every push
├── docker-compose.yml       # optional local Postgres + pgvector
├── TUTORIAL.md              # step-by-step guide (online, free tiers)
├── LABS.md                  # 14 hands-on labs, one per concept
└── DEMO_SCRIPT.md           # 10-minute demo plan
```

## 🔌 API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | which LLM, embedding model and DB are used; row counts |
| GET | `/api/directories` | 10 directories with article counts |
| GET | `/api/articles?directory=Payroll` | article list |
| GET | `/api/articles/KB-PAY-001` | one article (HTML) |
| POST | `/api/chat` | `{"question", "session_id", "directory"}` → answer + sources |
| POST | `/api/chat/stream` | same, streamed as NDJSON |
| POST | `/api/chat/reset` | clear chat memory |

Interactive docs: `/docs` on your Space URL (or http://localhost:8000/docs)

## 🛣️ Roadmap

This demo uses **RAG without fine-tuning**: the model reads the right articles at question time, so updating knowledge is as easy as editing a Markdown file and re-running `ingest`. Next steps:

1. **Hybrid search**: combine vector search with keyword search (HANA full-text index or Postgres `tsvector`), so exact terms like "W-2" or "KB-PAY-004" are never missed.
2. **Re-ranking**: retrieve 20 chunks, then let a cross-encoder model (for example `bge-reranker`) pick the best 4. Higher accuracy for little cost.
3. **Agentic RAG with LangGraph**: an agent that decides *how* to answer: search again with a better query, look up live employee data (leave balance from SuccessFactors APIs), or open an HR ticket.
4. **Fine-tuning (LoRA)**: teach the model the company's tone and terminology. Use it *with* RAG, not instead of it: fine-tuning teaches style, RAG supplies facts.
5. **Managed enterprise LLMs**: swap Groq for Amazon Bedrock, Azure OpenAI or SAP Generative AI Hub (one change in `get_llm()`), for enterprise SLAs and data agreements.
6. **Production hardening**: SSO login, role-based access per directory, persistent chat memory (HANA table or Redis), evaluation set with RAGAS, monitoring with LangSmith or Langfuse, deployment on SAP BTP (Cloud Foundry or Kyma) with SAP AI Core / Generative AI Hub.

## 🧪 Tests

```bash
pip install pytest
pytest -q
```

## 📄 License

MIT. Use it, learn from it, build on it.
