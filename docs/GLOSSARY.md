# 📖 Glossary: AI and project terms in plain English

| Term | Plain-English meaning | Where you meet it in this project |
|---|---|---|
| **AI model** | A program that has learned patterns from lots of data | Llama 3.1 and nomic-embed-text |
| **LLM (Large Language Model)** | An AI model that reads and writes text, like ChatGPT | Llama 3.1 8B writes the answers |
| **Parameters** | The numbers inside a model that store what it learned. "8B" = 8 billion | `llama3.1:8b` |
| **Weights** | Another word for the parameters; the file you download | `ollama pull` |
| **Quantization** | Compressing a model's numbers so it fits in less memory | Ollama models are quantized to ~4 bits |
| **Ollama** | An app that downloads and runs models on your own computer | Optional local mode (docs/LOCAL_SETUP.md) |
| **Groq** | A cloud service that runs open-source LLMs very fast, with a free API | Runs Llama 3.1 for the online app (`ChatGroq`) |
| **API key** | A password for programs, sent with each request | `GROQ_API_KEY` |
| **FastEmbed** | A small library that runs embedding models inside our Python app | `app/embeddings.py` |
| **Neon** | A free, serverless cloud PostgreSQL database with pgvector | `DATABASE_URL` |
| **Connection string** | One line with everything needed to reach a database | `postgresql://...?sslmode=require` |
| **Hugging Face Spaces** | Free hosting for AI apps | Runs the web app online |
| **GitHub Actions** | Automations that run on GitHub when you push code | Deploys the repo to the Space |
| **Secret (Space / GitHub)** | A hidden setting, like a password, that apps can read but people can't see after saving | `GROQ_API_KEY`, `DATABASE_URL`, `HF_TOKEN` |
| **Prompt** | The text you send to an LLM: instructions + context + question | `ANSWER_PROMPT` in `app/rag.py` |
| **System prompt** | The rules part of a prompt, which the model treats as instructions | The "RULES" block |
| **Token** | A piece of a word (about 3/4 of a word). Models read and write tokens | Streaming sends tokens to the browser |
| **Context window** | How many tokens a model can read at once | `num_ctx=8192` in `get_llm()` |
| **Temperature** | Creativity dial. 0 = focused and repeatable, 1 = creative | `LLM_TEMPERATURE=0.1` |
| **Hallucination** | When an LLM confidently makes something up | Prevented by prompt rules + `MIN_SCORE` |
| **Embedding** | Turning text into a list of numbers that captures its meaning | nomic-embed-text, 768 numbers |
| **Vector** | A list of numbers, like `[0.12, -0.53, ...]` | `REAL_VECTOR(768)` / `vector(768)` columns |
| **Dimensions** | How many numbers are in a vector | 768 |
| **Cosine similarity** | A score from about 0 to 1 for how similar two vectors are (1 = same meaning) | `COSINE_SIMILARITY` in HANA, `1 - (a <=> b)` in Postgres |
| **Vector database** | A database that can store vectors and find the most similar ones quickly | HANA Cloud vector engine, pgvector |
| **Vector index (HNSW)** | A "map" that makes similarity search fast on many vectors | Created in `postgres_store.py` |
| **Chunk** | A small piece of an article (about 1,000 characters) | `KB_CHUNKS` table |
| **Chunk overlap** | Characters repeated between neighbouring chunks so sentences aren't cut in half | `CHUNK_OVERLAP=150` |
| **Ingestion** | Loading documents into the database: split, embed, store | `scripts/ingest.py` |
| **Retrieval** | Finding the most relevant chunks for a question | `KnowledgeBaseRetriever` |
| **Top-k** | How many chunks we retrieve | `TOP_K=4` |
| **RAG** | Retrieval-Augmented Generation: retrieve chunks, add them to the prompt, generate an answer | The whole project |
| **Grounding** | Making the model answer from given facts rather than memory | "Answer ONLY using the CONTEXT" |
| **Citation** | The source article ID shown with the answer | `[KB-PAY-001]` |
| **Chat memory** | Remembering earlier messages in the conversation | `self.sessions` in `KnowledgeChatbot` |
| **Condense / standalone question** | Rewriting a follow-up into a full question using the chat history | `CONDENSE_PROMPT` |
| **LangChain** | A Python toolkit of ready-made pieces for LLM apps | `app/rag.py`, `scripts/ingest.py` |
| **LCEL** | LangChain Expression Language: joining steps with `|` | `ANSWER_PROMPT | llm | StrOutputParser()` |
| **Retriever** | A LangChain component that takes a question and returns documents | `KnowledgeBaseRetriever(BaseRetriever)` |
| **Fine-tuning** | Re-training a model on your own data to change its behaviour | Not used; on the roadmap |
| **LoRA** | A cheap way to fine-tune by training a small add-on instead of the whole model | Roadmap |
| **Hybrid search** | Combining vector (meaning) search with keyword search | Roadmap |
| **Re-ranking** | A second model that re-orders retrieved chunks by relevance | Roadmap |
| **Agent / Agentic RAG** | An LLM that decides which steps or tools to use, possibly in a loop | Roadmap (LangGraph) |
| **LangGraph** | LangChain's library for building agents as graphs of steps | Roadmap |
| **SAP HANA Cloud** | SAP's in-memory cloud database, part of SAP BTP | Main database |
| **SAP BTP** | SAP Business Technology Platform, SAP's cloud platform | Where HANA Cloud runs |
| **NCLOB** | A HANA column type for very large Unicode text | `BODY`, `CONTENT` columns |
| **REAL_VECTOR** | HANA's column type for vectors | `EMBEDDING REAL_VECTOR(768)` |
| **pgvector** | An extension that adds vectors to PostgreSQL | Fallback database |
| **Docker / container** | Packaged software that runs the same everywhere | Postgres in `docker-compose.yml` |
| **Virtual environment (venv)** | A private folder of Python libraries for one project | `.venv/` |
| **.env file** | A file of settings and secrets, kept out of Git | `.env` |
| **API** | A defined way for programs to talk to each other | `/api/chat` etc. |
| **REST endpoint** | One URL + method of an API, like `POST /api/chat` | `app/main.py` |
| **FastAPI** | A Python framework for building APIs | `app/main.py` |
| **Uvicorn** | The server program that runs FastAPI | `uvicorn app.main:app` |
| **Streaming** | Sending the answer piece by piece as it's written | `/api/chat/stream` (NDJSON) |
| **NDJSON** | Newline-delimited JSON: one JSON object per line | The streaming format |
| **Front matter** | The metadata block at the top of a Markdown file, between `---` lines | Every article |
| **Markdown** | A simple text format: `#` for headings, `-` for bullets | The articles |
