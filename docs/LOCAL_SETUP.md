# 💻 Optional: Run Everything on Your Own Computer

> **The main path is fully online and free: see [TUTORIAL.md](../TUTORIAL.md).** This guide is for later, if you want to run the same app offline on your laptop with Ollama and Docker.
>
> **Important:** in your `.env`, switch the providers to local:
> ```ini
> LLM_PROVIDER=ollama
> EMBEDDING_PROVIDER=ollama
> DATABASE_URL=
> ```
> Then the `PG_*` values (local Docker) or `HANA_*` values are used.
> File links in this guide are relative to the project root.

This guide walks you through the whole project like a video course, in **numbered steps**. Every step has:

- 🛠️ **Do this**: the exact commands (🪟 Windows and 🍎 Mac)
- ✅ **You should see**: the expected output, so you know it worked
- 💡 **What's happening**: a plain-English explanation of *what* it is, *why* the project needs it, and *where* it's used

Total time: about **60 to 90 minutes**, most of it waiting for downloads.

> **Tip:** Words in *italics* the first time you meet them are explained in [docs/GLOSSARY.md](docs/GLOSSARY.md).

---

## 📋 Contents

- [Part 0: The big picture](#part-0-the-big-picture)
- [Part 1: Check your computer](#part-1-check-your-computer)
- [Part 2: Install the tools](#part-2-install-the-tools)
- [Part 3: Download the AI models](#part-3-download-the-ai-models)
- [Part 4: Get the project](#part-4-get-the-project)
- [Part 5: Python environment](#part-5-python-environment)
- [Part 6: Settings (.env)](#part-6-settings-env)
- [Part 7: Start a database](#part-7-start-a-database)
- [Part 8: Check everything](#part-8-check-everything)
- [Part 9: Load the knowledge base (ingest)](#part-9-load-the-knowledge-base-ingest)
- [Part 10: Chat from the terminal](#part-10-chat-from-the-terminal)
- [Part 11: Run the web portal](#part-11-run-the-web-portal)
- [Part 12: How the code works (the journey of one question)](#part-12-how-the-code-works)
- [Part 13: Experiments to learn faster](#part-13-experiments-to-learn-faster)
- [Part 14: GitHub](#part-14-github)
- [Part 15: Troubleshooting](#part-15-troubleshooting)
- [Part 16: What's next (roadmap)](#part-16-whats-next)

---

## Part 0: The big picture

### What are we building?

An internal company portal (**SF Learning Hub**, styled like SAP SuccessFactors) with **50 knowledge base articles** in **10 directories** (HR Policies, Payroll, Benefits, and so on). On every page there is a **chat widget**. An employee types *"How many vacation days do I get?"* and the bot answers in plain English, **citing the exact article** it used.

### The key idea: RAG (Retrieval-Augmented Generation)

A *Large Language Model (LLM)* like Llama 3.1 has read a huge amount of public text, but it has **never seen your company's private policies**. There are two ways to fix that:

| Approach | How it works | Good for | Our choice |
|---|---|---|---|
| **Fine-tuning** | Re-train the model on your documents | Teaching tone and style | ❌ Not now: slow, needs GPUs, must re-train every time a policy changes, can still "make things up" |
| **RAG** | At question time, *find* the right paragraphs and *paste* them into the prompt | Facts that change | ✅ Yes: fast, cheap, always up to date, can cite sources |

RAG is like an **open-book exam**. The model doesn't memorize the book; we hand it the right pages for each question.

### The three steps of RAG

```
"When is payday?"
      │
      ▼
1. RETRIEVE  ── turn the question into numbers (an embedding), find the most similar
               article chunks in the database (HANA or Postgres)
      │
      ▼
2. AUGMENT   ── build a prompt:  RULES + those chunks + the question
      │
      ▼
3. GENERATE  ── Llama 3.1 writes the answer using ONLY those chunks, and cites [KB-PAY-001]
```

### The building blocks (and where each one lives)

| Piece | What it is (simple) | Why we need it | Where in the project |
|---|---|---|---|
| **Ollama** | An app that runs AI models on your own computer | Free, private, no API key | Called from `app/rag.py` |
| **Llama 3.1 8B** | The "brain" that writes answers (8 billion parameters) | Good quality, runs on a laptop | `LLM_MODEL` in `.env` |
| **nomic-embed-text** | A small model that turns text into 768 numbers (a *vector*) | Lets us search by *meaning*, not keywords | `EMBEDDING_MODEL` in `.env` |
| **LangChain** | A Python toolkit for building LLM apps | Ready-made pieces: prompts, retrievers, chains, memory | `app/rag.py`, `scripts/ingest.py` |
| **SAP HANA Cloud** | SAP's cloud database, with a built-in *vector engine* | Store articles + vectors next to SAP business data | `app/db/hana_store.py` |
| **PostgreSQL + pgvector** | A free database + vector extension | Backup plan if HANA isn't ready | `app/db/postgres_store.py` |
| **Docker** | Runs software in a sealed "container" | Starts Postgres with one command | `docker-compose.yml` |
| **FastAPI** | A Python web framework | The backend the browser talks to | `app/main.py` |
| **HTML/CSS/JS** | The web page | The portal and chat widget | `web/` |

---

## Part 1: Check your computer

### Step 1.1: Find your operating system and RAM

🛠️ **Do this**

🪟 **Windows:** press `Windows key + Pause/Break`, or open **Settings → System → About**. Look at **Installed RAM** and **System type**.

🍎 **Mac:** click the Apple menu → **About This Mac**. Look at **Chip** (Apple M1/M2/M3/M4 or Intel) and **Memory**.

💡 **What's happening:** The LLM runs *on your computer*, so memory (RAM) decides which model you can use:

| RAM | What to use |
|---|---|
| **16 GB or more** | ✅ `llama3.1:8b` (the plan) |
| **8 GB** | ⚠️ `llama3.2:3b` (smaller, faster, slightly less smart). Set `LLM_MODEL=llama3.2:3b` in `.env` later |
| **Less than 8 GB** | ❌ Use a different computer for the demo |

Apple Silicon Macs (M1 and newer) are very good at this. On Windows, an NVIDIA graphics card makes answers much faster, but it is not required.

Free disk space needed: about **10 GB** (models 5 GB, Docker 2 GB, Python packages 1 GB).

---

## Part 2: Install the tools

### Step 2.1: Install Python 3.11 or newer

**What:** Python is the programming language the whole backend is written in.
**Why:** LangChain, FastAPI and the database drivers are Python libraries.
**Where:** every `.py` file in `app/`, `scripts/` and `tests/`.

🛠️ **Do this**

🪟 **Windows:** download Python 3.12 from https://www.python.org/downloads/ and run the installer. ⚠️ **Tick "Add python.exe to PATH"** on the first screen, then click *Install Now*.

🍎 **Mac:** download Python 3.12 from https://www.python.org/downloads/ and run the `.pkg` installer. (Or with Homebrew: `brew install python@3.12`.)

Open a **new** terminal (🪟 *PowerShell* from the Start menu, 🍎 *Terminal* from Spotlight) and check:

```bash
# Windows
python --version
# Mac
python3 --version
```

✅ **You should see:** `Python 3.12.x` (anything 3.11 or higher is fine).

> 🍎 On Mac, use `python3` wherever this guide says `python` **until** you activate the virtual environment in Part 5. After that, `python` works.

### Step 2.2: Install Git

**What:** Git tracks changes to your code; GitHub stores it online.
**Why:** to publish `sf-knowledge-chatbot` on GitHub and keep a history of your changes.
**Where:** Part 14.

🛠️ **Do this**

🪟 **Windows:** download from https://git-scm.com/download/win and accept the defaults.
🍎 **Mac:** run `git --version`. If it isn't installed, macOS offers to install it. Click *Install*.

```bash
git --version
```

✅ **You should see:** `git version 2.4x.x`

Tell Git who you are (used to label your commits):

```bash
git config --global user.name "Gopi"
git config --global user.email "you@example.com"
```

### Step 2.3: Install VS Code (recommended)

**What:** a free code editor. **Why:** to read and edit the project comfortably. **Where:** everywhere.
Download from https://code.visualstudio.com and install the **Python** extension when it asks.

### Step 2.4: Install Ollama

**What:** an app that downloads and runs open-source AI models locally, and exposes them at `http://localhost:11434`.
**Why:** our LLM (Llama 3.1) and embedding model (nomic-embed-text) run inside Ollama. No cloud, no API key, no cost, and company data never leaves your laptop.
**Where:** `app/rag.py` calls Ollama through LangChain's `ChatOllama` and `OllamaEmbeddings`.

🛠️ **Do this**

🪟🍎 Download from https://ollama.com/download, install, and start the Ollama app. You'll see a llama icon in the system tray (🪟) or menu bar (🍎).

```bash
ollama --version
```

✅ **You should see:** `ollama version is 0.x.x`

### Step 2.5: Install Docker Desktop (for the Postgres fallback)

**What:** Docker runs pre-packaged software in isolated "containers".
**Why:** it starts a PostgreSQL database *with pgvector already installed* using one command, instead of a long manual install.
**Where:** `docker-compose.yml`, Part 7A.

🛠️ **Do this**

🪟 Download **Docker Desktop for Windows** from https://www.docker.com/products/docker-desktop/. It may ask to enable **WSL 2**; say yes and restart.
🍎 Download **Docker Desktop for Mac**, choosing **Apple Silicon** or **Intel** to match your chip.

Start Docker Desktop and wait until it says **Engine running**. Then:

```bash
docker --version
docker compose version
```

✅ **You should see:** `Docker version 2x.x` and `Docker Compose version v2.x`

> If you will only use SAP HANA Cloud, Docker is optional. We still recommend it as a demo backup.

---

## Part 3: Download the AI models

### Step 3.1: Download Llama 3.1 8B (the LLM)

```bash
ollama pull llama3.1:8b
```

✅ **You should see:** a progress bar, then `success`. The download is about **4.9 GB**.

💡 **What's happening:** You are downloading the model's *weights*: 8 billion numbers learned during training. "8B" = 8 billion *parameters*. The file is *quantized* (compressed to 4 bits per number) so it fits in laptop memory. **Where it's used:** `get_llm()` in `app/rag.py`, every time the bot writes an answer.

> 8 GB RAM? Run `ollama pull llama3.2:3b` instead (2 GB) and set `LLM_MODEL=llama3.2:3b` in Part 6.

### Step 3.2: Download nomic-embed-text (the embedding model)

```bash
ollama pull nomic-embed-text
```

✅ **You should see:** `success` (about **274 MB**).

💡 **What's happening:** An *embedding model* converts text into a list of **768 numbers** that capture its *meaning*. Texts with similar meaning get similar numbers, even if they use different words: *"When do I get paid?"* lands close to *"Pay Schedule and Payroll Calendar"*. **Where it's used:** `scripts/ingest.py` (to embed every article chunk once) and `KnowledgeBaseRetriever` in `app/rag.py` (to embed each question).

### Step 3.3: Say hello to the model

```bash
ollama run llama3.1:8b "In one sentence, what is SAP SuccessFactors?"
```

✅ **You should see:** a one-sentence answer after a few seconds. (The first run is slower because the model loads into memory.)

Now ask it something it **can't** know:

```bash
ollama run llama3.1:8b "How many vacation days do Nimbus Peak employees get?"
```

✅ **You should see:** a guess, or "I don't know". **This is exactly the problem RAG solves.** By Part 10, the same question will get the correct answer (*15 days, rising to 20 after 3 years and 25 after 7 years*) with a citation.

```bash
ollama list
```

✅ **You should see:** both `llama3.1:8b` and `nomic-embed-text:latest`.

---

## Part 4: Get the project

### Step 4.1: Get the code

**Option A: clone from GitHub** (the code is already at https://github.com/dharanig977/sf-knowledge-chatbot):

```bash
# Windows (PowerShell)
cd $HOME\Documents
git clone https://github.com/dharanig977/sf-knowledge-chatbot.git
cd sf-knowledge-chatbot

# Mac
cd ~/Documents
git clone https://github.com/dharanig977/sf-knowledge-chatbot.git
cd sf-knowledge-chatbot
```

If you clone, the repo is already connected to GitHub, so in Part 14 you can skip to Step 14.4.

**Option B: from the zip.** Download `sf-knowledge-chatbot.zip` and unzip it into your **Documents** folder. Then open a terminal there:

```bash
# Windows (PowerShell)
cd $HOME\Documents\sf-knowledge-chatbot

# Mac
cd ~/Documents/sf-knowledge-chatbot
```

💡 The zip already contains a Git history with one commit (a hidden `.git` folder), so in Part 14 you only need to create the GitHub repo and push.

### Step 4.2: Take a tour of the folders

```bash
# Windows
dir
# Mac
ls
```

✅ **You should see:** `app  docs  knowledge_base  scripts  tests  web  README.md  TUTORIAL.md  requirements.txt  docker-compose.yml ...`

Open the folder in VS Code (`code .`) and look at one article, for example `knowledge_base/payroll/KB-PAY-001-pay-schedule.md`:

```markdown
---
id: KB-PAY-001
title: Pay Schedule and Payroll Calendar
directory: Payroll
summary: When you get paid, ...
tags: [payday, pay schedule, ...]
owner: People Services - Payroll
last_updated: 2026-11-01
---
# Pay Schedule and Payroll Calendar
...
```

💡 **What's happening:** The block between `---` lines is *front matter*: the article's **metadata** (ID, title, directory). Below it is the article **body** in *Markdown*. In a real company, these articles would be exported from SuccessFactors, SharePoint or ServiceNow. Our 50 fictional articles are realistic stand-ins. **Where it's used:** `app/knowledge.py` reads these files; the metadata becomes database columns.

---

## Part 5: Python environment

### Step 5.1: Create a virtual environment

```bash
# Windows
python -m venv .venv
# Mac
python3 -m venv .venv
```

✅ **You should see:** no output, and a new `.venv` folder.

💡 **What's happening:** A *virtual environment* is a private box of Python libraries just for this project, so it can't clash with other projects. **Where:** the `.venv/` folder (ignored by Git through `.gitignore`).

### Step 5.2: Activate it

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Mac
source .venv/bin/activate
```

✅ **You should see:** `(.venv)` at the start of your prompt.

> 🪟 If PowerShell says *"running scripts is disabled"*, run this once, then try again:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

⚠️ **Activate the environment every time you open a new terminal** for this project.

### Step 5.3: Install the libraries

```bash
pip install -r requirements.txt
```

✅ **You should see:** lots of `Downloading...` lines, ending in `Successfully installed fastapi-... langchain-core-... hdbcli-... psycopg-...`. Takes 1 to 3 minutes.

💡 **What's happening:** `requirements.txt` lists every library with an exact version, so the project works the same on every computer. Open it; every line has a comment saying what it's for. The important ones:

| Library | Used for | Used in |
|---|---|---|
| `langchain-core` | prompts, retriever, chains, messages | `app/rag.py` |
| `langchain-ollama` | talking to Ollama | `app/rag.py` |
| `langchain-text-splitters` | cutting articles into chunks | `scripts/ingest.py` |
| `hdbcli` | SAP's official HANA driver | `app/db/hana_store.py` |
| `psycopg` + `pgvector` | PostgreSQL driver + vector type | `app/db/postgres_store.py` |
| `fastapi` + `uvicorn` | the web server | `app/main.py` |

---

## Part 6: Settings (.env)

### Step 6.1: Create your .env file

```bash
# Windows
copy .env.example .env
# Mac
cp .env.example .env
```

Open `.env` in VS Code. The most important line:

```ini
VECTOR_DB=postgres     # or: hana
```

💡 **What's happening:** `.env` holds settings and **secrets** (like your HANA password) outside the code. `app/config.py` reads it automatically when the app starts. Changing `VECTOR_DB` switches the entire app between HANA and Postgres **without changing any code**. That works because both database classes follow the same contract (`app/db/base.py`).

⚠️ `.env` is listed in `.gitignore`, so it is **never uploaded to GitHub**. Never put passwords in `.env.example`.

---

## Part 7: Start a database

You need **one** database running. For the demo, set up **Postgres first** (10 minutes, reliable), then add **HANA** if your trial is ready.

### Option 7A: PostgreSQL + pgvector with Docker (fallback, easiest)

#### Step 7A.1: Start the container

Make sure Docker Desktop is running, then in the project folder:

```bash
docker compose up -d
```

✅ **You should see:**

```
[+] Running 3/3
 ✔ Network sf-knowledge-chatbot_default  Created
 ✔ Volume "sf-knowledge-chatbot_pgdata"  Created
 ✔ Container sf-knowledge-db             Started
```

(The first time, Docker downloads the `pgvector/pgvector:pg16` image, about 150 MB.)

#### Step 7A.2: Check it's healthy

```bash
docker compose ps
```

✅ **You should see:** `sf-knowledge-db ... Up ... (healthy) ... 0.0.0.0:5432->5432/tcp`

💡 **What's happening:** `docker-compose.yml` tells Docker: *run Postgres 16 with pgvector, create user `sfbot` / password `sfbot` / database `sfknowledge`, expose it on port 5432, and keep data in a volume called `pgdata`.* Those values match the `PG_*` lines in `.env`, so nothing else needs to change.

*pgvector* adds a `vector(768)` column type and the `<=>` operator (cosine distance) to Postgres. That's what turns an ordinary database into a *vector database*.

Useful later:

```bash
docker compose stop      # pause (keeps data)
docker compose start     # resume
docker compose down -v   # delete everything, start fresh
```

### Option 7B: SAP HANA Cloud (the main design)

Follow **[docs/HANA_SETUP.md](docs/HANA_SETUP.md)** to create a free HANA Cloud instance and get its host, user and password. Then edit `.env`:

```ini
VECTOR_DB=hana
HANA_HOST=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.hana.trial-us10.hanacloud.ondemand.com
HANA_PORT=443
HANA_USER=DBADMIN
HANA_PASSWORD=your-password
```

💡 **What's happening:** HANA Cloud has a built-in **vector engine**. Our tables use:

- `REAL_VECTOR(768)`: a column that stores the 768 numbers for each chunk
- `NCLOB`: a large text column for the full article body
- `TO_REAL_VECTOR('[0.1, ...]')`: converts text into a vector when inserting
- `COSINE_SIMILARITY(a, b)`: scores how similar two vectors are (1.0 = identical meaning)

See `app/db/hana_store.py`. Compare it side by side with `app/db/postgres_store.py`: same methods, different SQL dialect.

---

## Part 8: Check everything

### Step 8.1: Run the setup checker

```bash
python -m scripts.check_setup
```

✅ **You should see:**

```
✅ Python 3.12.7
✅ Ollama is running at http://localhost:11434
✅ Model 'llama3.1:8b' is downloaded
✅ Model 'nomic-embed-text' is downloaded
✅ Embeddings work (768 numbers per text)
✅ Database 'postgres' connected: {'database': 'postgres', 'articles': 0, 'chunks': 0}

🎉 All good! Next: python -m scripts.ingest
```

Any ❌ line comes with a 👉 hint telling you how to fix it. Also see [Part 15](#part-15-troubleshooting).

💡 **What's happening:** `scripts/check_setup.py` pings Ollama, embeds the word "hello" to prove embeddings work (and that the vector really has 768 numbers), and connects to your database. It also creates the empty tables. Running `python -m scripts.check_setup` (with `-m`) runs it as a module so it can import the `app` package.

---

## Part 9: Load the knowledge base (ingest)

### Step 9.1: Run the ingest script

```bash
python -m scripts.ingest
```

✅ **You should see** (takes 1 to 3 minutes):

```
📚 Found 50 articles in .../knowledge_base
🗄️  Using database: postgres
  [ 1/50] KB-BEN-001  11 chunks  Medical, Dental and Vision Plans
  [ 2/50] KB-BEN-002  10 chunks  Open Enrollment and Qualifying Life Events
  ...
  [50/50] KB-TRV-005  13 chunks  Relocation Assistance

✅ Done: {'database': 'postgres', 'articles': 50, 'chunks': 535}  in 95s
```

💡 **What's happening:** this is the "build the library index" step. For every article, `scripts/ingest.py`:

1. **Reads** the Markdown file (`load_articles()` in `app/knowledge.py`).
2. **Saves** the full article into `KB_ARTICLES` (body in `NCLOB`/`TEXT`, plus title, directory, tags, owner, date). The portal reads from here.
3. **Splits** it into *chunks* of about 1,000 characters (`split_article()`):
   - first by headings (`MarkdownHeaderTextSplitter`), so each section stays together,
   - then by size (`RecursiveCharacterTextSplitter`) with **150 characters of overlap**, so a sentence cut at a boundary still appears whole in one chunk.
   - The article title is added to the top of each chunk so every chunk "knows" where it came from.
4. **Embeds** each chunk with nomic-embed-text → 768 numbers. We add the prefix `search_document: `, which this model was trained to expect.
5. **Saves** chunk text + vector into `KB_CHUNKS`.

**Why chunks?** An LLM can only read a limited amount of text at once (its *context window*), and smaller pieces give more precise search results. We send the model the 4 best chunks, not 50 whole articles.

### Step 9.2: Look inside the database (optional but fun)

**Postgres:**

```bash
docker exec -it sf-knowledge-db psql -U sfbot -d sfknowledge
```

```sql
SELECT article_id, title, directory FROM kb_articles LIMIT 5;
SELECT chunk_id, left(content, 60), vector_dims(embedding) FROM kb_chunks LIMIT 3;
\q
```

**HANA:** open **SAP HANA Database Explorer** from HANA Cloud Central → *SQL Console*:

```sql
SELECT ARTICLE_ID, TITLE, DIRECTORY FROM KB_ARTICLES;
SELECT CHUNK_ID, CARDINALITY(EMBEDDING) AS DIMS FROM KB_CHUNKS LIMIT 3;
```

✅ You'll see your articles, and `768` as the vector size.

---

## Part 10: Chat from the terminal

### Step 10.1: Ask one question

```bash
python -m scripts.ask -q "How many vacation days do I get?"
```

✅ **You should see** something like (wording varies, because LLMs aren't word-for-word repeatable):

```
🤖 You get vacation days based on your years of service [KB-TOF-001]:
- 0 to less than 3 years: 15 days
- 3 to less than 7 years: 20 days
- 7 years or more: 25 days
Vacation accrues every pay period from your first day [KB-TOF-001].

   (searched for: How many vacation days do I get?)
   📄 KB-TOF-001  Vacation Policy and Accrual  [Time Off]  score=0.712
   📄 KB-ONB-005  New Hire Frequently Asked Questions  [Onboarding]  score=0.655
```

Compare with Step 3.3. **Same model, now with the right page in front of it.** 🎉

### Step 10.2: Interactive chat with memory

```bash
python -m scripts.ask
```

Try this conversation:

```
You: How many vacation days do I get after 4 years?
You: And how many can I carry over?
You: What about after 8 years?
You: reset
You: exit
```

💡 **What's happening:** your second and third questions don't say "vacation". The bot uses **chat memory** to rewrite them first. Watch the `(searched for: ...)` line: *"And how many can I carry over?"* becomes something like *"How many vacation days can I carry over to next year?"*. That's the **condense step** (`CONDENSE_PROMPT` in `app/rag.py`). Without it, the database search would have no idea what "it" or "that" means.

### Step 10.3: Filter by directory

```bash
python -m scripts.ask -d "Travel and Expenses" -q "What is the hotel limit in New York?"
```

✅ The sources are all `KB-TRV-...` articles, and the answer is **350 dollars per night** (New York is a high-cost city).

### Step 10.4: Ask something that is NOT in the knowledge base

```bash
python -m scripts.ask -q "What is the company's stock price today?"
```

✅ **You should see:** *"I couldn't find that in the knowledge base. Please contact the People Services Desk..."*

💡 **What's happening:** two safety nets stop the bot from *hallucinating* (making things up):
1. Chunks scoring below `MIN_SCORE` (0.40) are thrown away. If none are left, we return the "not found" message without even calling the LLM.
2. The prompt rule *"Answer ONLY using the CONTEXT... Do not guess."*

---

## Part 11: Run the web portal

### Step 11.1: Start the backend

```bash
uvicorn app.main:app --reload
```

✅ **You should see:**

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
✅ Connected to postgres: {'database': 'postgres', 'articles': 50, 'chunks': 535}
INFO:     Application startup complete.
```

💡 **What's happening:** *Uvicorn* is the web server; `app.main:app` means "the object called `app` in `app/main.py`". `--reload` restarts automatically when you edit code (handy while learning; leave it off during the demo). Keep this terminal open. Closing it stops the website.

### Step 11.2: Open the portal

Go to **http://localhost:8000** in your browser.

✅ **You should see:** the *SF Learning Hub* with a dark shell bar, the 10 directories on the left, 10 tiles, and an **Ask Hub Assistant** button bottom-right.

Try:
1. Click **Payroll** → **Understanding Your Payslip**. That's a full article read from the database.
2. Type `phish` in the top search box → jump to the phishing article.
3. Click **💬 Ask Hub Assistant** → click a suggestion chip. Watch the answer **stream** in word by word.
4. Click a citation like `KB-PAY-001` in the answer → the article opens.
5. Set **Search in** to *Benefits* and ask *"What does the company contribute?"*.
6. Ask a follow-up. Click **↺** to start a new conversation (clears memory).

### Step 11.3: Explore the API

Open **http://localhost:8000/docs**. FastAPI generates this page automatically from the code. Open `POST /api/chat` → **Try it out** → send:

```json
{ "question": "When is payday?", "session_id": "test", "directory": "Payroll" }
```

✅ You get JSON with `answer`, `sources` and `standalone_question`. **This is what the chat widget calls behind the scenes** (it uses the streaming version, `/api/chat/stream`).

---

## Part 12: How the code works

### The journey of one question

Follow *"How many can I carry over?"* (asked after a vacation question) through the code:

```
web/app.js  sendQuestion()
   │  POST /api/chat/stream  {question, session_id, directory}
   ▼
app/main.py  chat_stream()            ← validates directory, starts streaming
   ▼
app/rag.py  KnowledgeChatbot.stream()
   ├─ _recent(session_id)             ← last 6 Q&A pairs (chat memory)
   ├─ _standalone()  CONDENSE_PROMPT | llm   → "How many vacation days can I carry over?"
   ├─ _retrieve()    KnowledgeBaseRetriever
   │     ├─ embeddings.embed_query("search_query: ...")   → 768 numbers   (Ollama)
   │     └─ store.search(vector, k=4, directory)          → top 4 chunks  (HANA / Postgres)
   │           HANA:     ORDER BY COSINE_SIMILARITY(EMBEDDING, TO_REAL_VECTOR(?)) DESC
   │           Postgres: ORDER BY embedding <=> %s
   ├─ yield {"type": "sources", ...}  ← the UI shows sources first
   ├─ ANSWER_PROMPT | llm | StrOutputParser   .stream(...)
   │     yield {"type": "token", "text": "..."}   ← word by word         (Ollama)
   └─ _remember()                     ← save Q + A into memory
```

### File by file

**`app/config.py`**: one `Settings` class. Every value can be overridden in `.env` (for example, `TOP_K=6`). Imported everywhere as `settings`.

**`app/knowledge.py`**: the list of 10 `DIRECTORIES` (name, folder, icon) and `load_articles()`, which splits each file into YAML metadata + body.

**`app/db/base.py`**: the *abstract class* `VectorStore` with 7 methods: `create_schema`, `upsert_article`, `insert_chunks`, `search`, `list_articles`, `get_article`, `stats`. This is a *contract*: any database that implements these methods works with the rest of the app.

**`app/db/__init__.py`**: `get_store()` reads `VECTOR_DB` and returns a `HanaStore` or `PostgresStore`. This is the only place that knows both exist.

**`app/db/hana_store.py`** and **`app/db/postgres_store.py`**: the two implementations. Read the `search()` method of each; that's the heart of vector search.

**`app/rag.py`**: the RAG logic, built from LangChain pieces:
- `KnowledgeBaseRetriever` extends LangChain's `BaseRetriever`, so it works like any other LangChain retriever (`.invoke(query)` returns `Document` objects).
- `CONDENSE_PROMPT` and `ANSWER_PROMPT` are `ChatPromptTemplate`s with a `MessagesPlaceholder("history")` where chat memory is inserted.
- `prompt | llm | StrOutputParser()` is *LCEL* (LangChain Expression Language): the pipe `|` passes the output of one step into the next, like a production line.
- `format_context()` labels each chunk with `[KB-XXX-000]`, which is how the model knows what to cite.

**`app/main.py`**: FastAPI routes. `lifespan()` builds one chatbot when the server starts. Slow LLM calls run in a thread pool so the server stays responsive.

**`scripts/ingest.py`**: split → embed → store (Part 9).

**`web/app.js`**: hash routing (`#/dir/payroll`, `#/article/KB-PAY-001`), the search box, and `sendQuestion()`, which reads the streamed response line by line.

### The prompt (the most important 10 lines in the project)

Open `ANSWER_PROMPT` in `app/rag.py`. Each rule has a job:

| Rule | Why |
|---|---|
| "Answer ONLY using the CONTEXT" | Prevents made-up answers |
| "If the context does not contain the answer, say: ..." | Gives the model a safe way out |
| "cite the article ID in square brackets" | Makes answers checkable; the UI turns them into links |
| "Be concise... bullet points" | Readable answers in a small chat window |

`LLM_TEMPERATURE=0.1` makes the model focused and factual. Higher values (0.7+) make it more creative, which we don't want for HR policy.

---

## Part 13: Experiments to learn faster

Change one thing at a time in `.env`, restart `uvicorn` (or re-run `scripts.ask`), and ask the same question. Write down what changes.

| # | Experiment | What you'll learn |
|---|---|---|
| 1 | `TOP_K=1`, then `TOP_K=8` | Too few chunks = missing facts; too many = slower, more noise |
| 2 | `MIN_SCORE=0.7` | Too strict = "not found" for valid questions |
| 3 | `LLM_TEMPERATURE=0.9` | Answers become chattier and less reliable |
| 4 | `LLM_MODEL=llama3.2:3b` (after `ollama pull llama3.2:3b`) | Speed vs quality trade-off |
| 5 | Edit `KB-TOF-001` to say 18 days, run `python -m scripts.ingest`, ask again | **Why RAG beats fine-tuning**: knowledge updates in a minute |
| 6 | Add your own article in `knowledge_base/time-off/` (copy the front matter format, new ID like `KB-TOF-006`), re-ingest | How to grow the knowledge base |
| 7 | Switch `VECTOR_DB` between `postgres` and `hana`, re-ingest, compare scores | Both databases give the same results: the abstraction works |
| 8 | Remove rule 2 from `ANSWER_PROMPT`, ask about the stock price | See hallucination happen, and why guardrails matter |

Run the offline tests any time:

```bash
pip install pytest
pytest -q
```

✅ `4 passed`

---

## Part 14: GitHub

Let's publish the project as **`sf-knowledge-chatbot`** on your GitHub account (`dharanig977`).

**What:** GitHub is a website that stores Git repositories online. **Why:** an online backup before the demo, and a link you can share. **Where:** https://github.com/dharanig977/sf-knowledge-chatbot once you're done.

### Step 14.1: Create the empty repository on GitHub

1. Sign in at https://github.com, click **+** (top right) → **New repository**.
2. **Repository name:** `sf-knowledge-chatbot`
3. **Description:** *AI chatbot for internal knowledge base articles: RAG with LangChain, Llama 3.1, SAP HANA Cloud*
4. Choose **Private** for now (you can make it public later).
5. ⚠️ **Don't** tick "Add a README", ".gitignore" or "license". The project already has them, and ticking them causes a conflict.
6. Click **Create repository**.

✅ **You should see:** a page titled *"Quick setup"* with your repo URL.

### Step 14.2: Check what will be uploaded

In your project folder:

```bash
git status
git log --oneline
```

✅ **You should see:** `On branch main ... nothing to commit, working tree clean` and one commit, *"Initial commit: SF knowledge chatbot..."*.

Make sure **`.env` and `.venv/` are not listed** if you run `git status` after creating them. `.gitignore` keeps them (and your passwords) out of GitHub.

> If you changed files since unzipping, save a new snapshot first:
> `git add .` then `git commit -m "My changes"`

### Step 14.3: Connect and push

```bash
git remote add origin https://github.com/dharanig977/sf-knowledge-chatbot.git
git push -u origin main
```

The first push opens a browser window (or asks for credentials) to sign in to GitHub. Approve it.

✅ **You should see:** something like `Writing objects: 100% ... To https://github.com/dharanig977/sf-knowledge-chatbot.git  * [new branch] main -> main`. Refresh the GitHub page: your files and README appear.

💡 **What's happening:** `remote add origin` tells your local repository where its online copy lives (called "origin"). `push -u origin main` uploads the `main` branch and remembers the link, so next time `git push` is enough.

> 🔐 If Git asks for a **password** in the terminal, GitHub needs a *personal access token* instead: GitHub → Settings → Developer settings → Personal access tokens → **Generate new token (classic)** with the `repo` box ticked. Paste the token as the password. Installing **GitHub Desktop** or the **GitHub CLI** (`gh auth login`) avoids this entirely.

### Step 14.4: The everyday loop for future changes

```bash
git status                       # what changed?
git add .                        # stage all changes
git commit -m "Add Time Off article about volunteering"
git push                         # upload to GitHub
```

💡 `add` chooses which changes go into the next snapshot, `commit` saves the snapshot locally with a message, and `push` uploads it to GitHub.

### Step 14.5: Make the repo public (when you're ready to share)

GitHub → your repo → **Settings** → scroll to **Danger Zone** → **Change visibility** → **Public**. Double-check there are no passwords in any file first.

### Step 14.6: For your next project (starting without a .git folder)

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

---

## Part 15: Troubleshooting

| Problem | Fix |
|---|---|
| `python` not found (🪟) | Reinstall Python and tick **Add to PATH**, then open a new terminal |
| `python` not found (🍎) | Use `python3`, or activate the venv first |
| PowerShell: "running scripts is disabled" | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `ModuleNotFoundError: No module named 'app'` | Run commands from the project folder, with `python -m scripts.xxx` (not `python scripts/xxx.py`) |
| `ModuleNotFoundError` for fastapi, langchain... | Activate the venv (`(.venv)` must show), then `pip install -r requirements.txt` |
| ❌ Ollama is running | Start the Ollama app (or run `ollama serve` in another terminal) |
| ❌ Model not downloaded | `ollama pull llama3.1:8b` / `ollama pull nomic-embed-text` |
| Postgres: connection refused | Start Docker Desktop, then `docker compose up -d`; check `docker compose ps` says healthy |
| Port 5432 already in use | Another Postgres is running. Stop it, or change `"5432:5432"` to `"5433:5432"` in `docker-compose.yml` and set `PG_PORT=5433` |
| HANA: connection timeout | Your HANA instance is **stopped** (trial instances stop every night). Start it in HANA Cloud Central. Check *Allowed connections* includes your IP |
| HANA: authentication failed | Check `HANA_USER`/`HANA_PASSWORD`; the DBADMIN password may have expired, so reset it in HANA Cloud Central |
| HANA: `invalid datatype: REAL_VECTOR` | Your instance is too old for the vector engine. Create a new instance (see docs/HANA_SETUP.md) |
| Portal says "Could not load the portal" | Run `python -m scripts.ingest` first; check the uvicorn terminal for errors |
| Answers are very slow (over 60 seconds) | Normal on CPU-only laptops for the first question. Close other apps, or use `llama3.2:3b`. Warm the model up before the demo |
| Answer says "couldn't find" for a valid question | Lower `MIN_SCORE` to 0.35, or raise `TOP_K` to 6 |
| `expected 768 dimensions` error | You changed the embedding model. Set `EMBEDDING_DIM` to its size and re-run ingest |

---

## Part 16: What's next

Great work! You've built a production-shaped RAG system. Where to go from here (also in README):

1. **Hybrid search**: vector + keyword search together, so exact codes like "W-2" always match.
2. **Re-ranking**: fetch 20 chunks, let a re-ranker model choose the best 4.
3. **Agentic RAG with LangGraph**: an agent that can search again, call SuccessFactors APIs (for example, "what's *my* leave balance?") or open a ticket.
4. **Fine-tuning (LoRA)**: teach company tone, combined with RAG for facts.
5. **Production**: SSO, permissions per directory, saved chat history, automatic evaluation, deployment on SAP BTP with SAP AI Core.

Now head to **[DEMO_SCRIPT.md](DEMO_SCRIPT.md)** to rehearse your demo. 🚀
