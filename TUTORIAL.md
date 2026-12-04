# 🎓 Step-by-Step Tutorial: The SF Knowledge Chatbot, Fully Online and Free

This guide puts the whole project online using **free tiers only**. **Nothing is installed on your computer.** Everything happens in your web browser.

Every step has:

- 🛠️ **Do this**: exactly what to click or type
- ✅ **You should see**: what it looks like when it worked
- 💡 **What's happening**: *what* each service is, *why* the project needs it, and *where* it's used in the code

Total time: about **45 minutes**. Most of it is waiting for the first build.

> Words in *italics* the first time you meet them are explained in [docs/GLOSSARY.md](docs/GLOSSARY.md).

---

## 📋 Contents

- [Part 0: The big picture](#part-0-the-big-picture)
- [Part 1: The free accounts you need](#part-1-the-free-accounts-you-need)
- [Part 2: Groq, the LLM (Llama 3.1)](#part-2-groq-the-llm)
- [Part 3: Neon, the database (Postgres + pgvector)](#part-3-neon-the-database)
- [Part 4: Hugging Face, where the app runs](#part-4-hugging-face-where-the-app-runs)
- [Part 5: Connect GitHub to Hugging Face (auto-deploy)](#part-5-connect-github-to-hugging-face)
- [Part 6: Add your secrets and start the app](#part-6-add-your-secrets-and-start-the-app)
- [Part 7: Use the portal and the chatbot](#part-7-use-the-portal-and-the-chatbot)
- [Part 8: Look inside the database](#part-8-look-inside-the-database)
- [Part 9: How the code works (the journey of one question)](#part-9-how-the-code-works)
- [Part 10: Experiments to learn faster](#part-10-experiments-to-learn-faster)
- [Part 11: Switch to SAP HANA Cloud](#part-11-switch-to-sap-hana-cloud)
- [Part 12: Troubleshooting](#part-12-troubleshooting)
- [Part 13: What's next](#part-13-whats-next)

---

## Part 0: The big picture

### What are we building?

An internal company portal called **SF Learning Hub**, styled like SAP SuccessFactors. It has **50 knowledge base articles** in **10 directories** (HR Policies, Payroll, Benefits, and so on), and a **chat widget** on every page. An employee asks *"How many vacation days do I get?"* and gets a plain-English answer that **cites the exact article** it came from.

### The key idea: RAG (Retrieval-Augmented Generation)

A *Large Language Model (LLM)* like Llama 3.1 has read a huge amount of public text, but it has **never seen your company's private policies**. There are two ways to fix that:

| Approach | How it works | Our choice |
|---|---|---|
| **Fine-tuning** | Re-train the model on your documents | ❌ Not now: slow, needs GPUs, must be redone for every policy change, can still make things up |
| **RAG** | At question time, *find* the right paragraphs and *paste* them into the prompt | ✅ Yes: fast, free, always up to date, cites sources |

RAG is like an **open-book exam**. The model doesn't memorize the book; we hand it the right pages for each question.

```
"When is payday?"
      │
      ▼
1. RETRIEVE  ── turn the question into 768 numbers (an embedding), find the most
               similar article chunks in the database
      │
      ▼
2. AUGMENT   ── build a prompt:  RULES + those chunks + the question
      │
      ▼
3. GENERATE  ── Llama 3.1 writes the answer using ONLY those chunks, citing [KB-PAY-001]
```

### The online building blocks

| Piece | What it is (simple) | Why we need it | Where in the project |
|---|---|---|---|
| **GitHub** | Website that stores your code | The "source of truth"; every push redeploys the app | Your repo `dharanig977/sf-knowledge-chatbot` |
| **Groq** | A cloud service that runs open-source LLMs very fast, with a free API | Runs **Llama 3.1** for us, so no powerful laptop is needed | `get_llm()` in `app/rag.py` |
| **FastEmbed + nomic-embed-text** | A small embedding model that runs *inside our app* | Turns text into 768 numbers for meaning-based search. No account, no key | `app/embeddings.py` |
| **Neon** | Free cloud PostgreSQL database with the *pgvector* extension | Stores the articles and their vectors; does the similarity search | `app/db/postgres_store.py` |
| **SAP HANA Cloud** (optional) | SAP's cloud database with a built-in vector engine | The "SAP-native" option; switch with one setting | `app/db/hana_store.py` |
| **Hugging Face Spaces** | Free hosting for AI apps | Runs our web app 24/7 at a public URL | `Dockerfile` |
| **GitHub Actions** | Robots that run when you push code | Copies your code to Hugging Face automatically | `.github/workflows/deploy-to-huggingface.yml` |
| **LangChain** | Python toolkit for LLM apps | Prompts, retriever, chains, chat memory | `app/rag.py` |
| **FastAPI** | Python web framework | The backend the browser talks to | `app/main.py` |

### How they connect

```
 You edit code ──push──► GitHub ──GitHub Action──► Hugging Face Space (runs the app, free)
                                                      │
              employee's browser ◄── portal + chat ───┤
                                                      ├──► Groq API: Llama 3.1 writes answers
                                                      ├──► FastEmbed (inside the app): text → 768 numbers
                                                      └──► Neon Postgres + pgvector (or SAP HANA Cloud)
```

---

## Part 1: The free accounts you need

| # | Service | Sign up at | Credit card? | You'll get |
|---|---|---|---|---|
| 1 | **GitHub** | https://github.com | No | ✅ Already done: `dharanig977/sf-knowledge-chatbot` |
| 2 | **Groq** | https://console.groq.com | No | An API key (`gsk_...`) |
| 3 | **Neon** | https://neon.tech | No | A connection string (`postgresql://...`) |
| 4 | **Hugging Face** | https://huggingface.co/join | No | A Space (your app's home) and an access token |
| 5 | *(optional)* **SAP BTP trial** | https://account.hanatrial.ondemand.com | No | A HANA Cloud database (Part 11) |

You'll need three secrets by the end. Keep them in a private note as you go, and **never paste them into GitHub files**:

```
GROQ_API_KEY = gsk_...
DATABASE_URL = postgresql://...?sslmode=require
HF_TOKEN     = hf_...
```

---

## Part 2: Groq, the LLM

**What:** Groq runs open-source models on special chips (LPUs) that make them answer very fast. **Why:** Llama 3.1 8B needs a lot of memory to run; Groq runs it for us for free, and returns answers in about a second. **Where:** `get_llm()` in `app/rag.py` creates a LangChain `ChatGroq` object using your key.

### Step 2.1: Create your Groq account

🛠️ Go to https://console.groq.com and sign in with Google or GitHub.

✅ **You should see:** the GroqCloud dashboard.

### Step 2.2: Try the model in the Playground

🛠️ Click **Playground**. In the model list on the right, choose **llama-3.1-8b-instant**. Type:

```
How many vacation days do Nimbus Peak employees get?
```

✅ **You should see:** a guess, or "I don't have that information".

💡 **This is exactly the problem RAG solves.** The model has never seen Nimbus Peak's policies. By Part 7, the same question gets the right answer (*15 days, rising to 20 after 3 years and 25 after 7 years*) with a citation.

### Step 2.3: Create an API key

🛠️ Click **API Keys** → **Create API Key** → name it `sf-knowledge-chatbot` → **Submit**. **Copy the key now** (it starts with `gsk_`). Groq shows it only once.

✅ Save it in your private note as `GROQ_API_KEY`.

💡 An *API key* is like a password for programs. Our app sends it with every request so Groq knows the request is yours.

**Free-tier limits** (Groq's numbers can change; check *Settings → Limits* in the console): `llama-3.1-8b-instant` allows about 30 requests per minute and over 14,000 per day, which is far more than a demo needs. `llama-3.3-70b-versatile` is smarter but has a lower daily limit.

---

## Part 3: Neon, the database

**What:** Neon is a free, *serverless* PostgreSQL database in the cloud. It includes **pgvector**, an extension that adds a `vector` column type and fast similarity search. **Why:** we need somewhere online to store the 50 articles and their 535 chunk vectors, and to find "the 4 chunks most similar to this question". **Where:** `app/db/postgres_store.py` connects using `DATABASE_URL`.

> If Claude already created the Neon project for you, skip to Step 3.3 to copy the connection string.

### Step 3.1: Create your Neon account

🛠️ Go to https://neon.tech → **Sign up** (Google or GitHub is easiest).

### Step 3.2: Create a project

🛠️ Click **New Project**:
- **Project name:** `sf-knowledge-chatbot`
- **Postgres version:** the default (17 or newer)
- **Region:** choose the one closest to you. AWS US East is closest to Hugging Face's servers, which makes answers a little faster.
- Click **Create project**.

✅ **You should see:** a project dashboard with a database called `neondb`.

### Step 3.3: Copy the connection string

🛠️ On the project dashboard, click **Connect**. Make sure **Connection pooling** is on, and copy the string. It looks like:

```
postgresql://neondb_owner:AbC123...@ep-cool-name-123456-pooler.us-east-2.aws.neon.tech/neondb?sslmode=require
```

✅ Save it in your private note as `DATABASE_URL`. Make sure it ends with `?sslmode=require` (it may also have `&channel_binding=require`; that's fine).

💡 A *connection string* packs everything needed to reach a database (user, password, server address, database name) into one line. `sslmode=require` means the connection is encrypted.

You do **not** need to create any tables. The app creates them and loads the articles by itself the first time it starts (the `AUTO_INGEST` setting).

> **Alternative: Supabase.** Create a project at https://supabase.com, then click **Connect** and copy the **Session pooler** string (not "Direct connection", which needs IPv6). Use it as `DATABASE_URL`, adding `?sslmode=require` if it isn't there.

---

## Part 4: Hugging Face, where the app runs

**What:** Hugging Face is the main website of the open-source AI community. **Spaces** is its free hosting for AI demo apps. **Why:** the app needs a computer that's always on with a public web address. A free Space gives us 2 CPUs and 16 GB of memory. **Where:** the `Dockerfile` tells the Space how to build and start the app, and the top of `README.md` (the `sdk: docker` block) tells Hugging Face it's a Docker app.

### Step 4.1: Create your account

🛠️ Go to https://huggingface.co/join and sign up. Confirm your email (Spaces won't work until you do). Note your **username**; you'll need it.

### Step 4.2: Create the Space

🛠️ Go to https://huggingface.co/new-space and fill in:
- **Space name:** `sf-knowledge-chatbot`
- **License:** MIT
- **Select the Space SDK:** **Docker** → template **Blank**
- **Space hardware:** **CPU basic (free)**
- **Visibility:** Public (anyone with the link can use the demo) or Private (only you, when signed in)
- Click **Create Space**.

✅ **You should see:** an empty Space page saying it's waiting for files.

Your app's address will be `https://<your-hf-username>-sf-knowledge-chatbot.hf.space`.

### Step 4.3: Create an access token

🛠️ Click your profile picture → **Settings** → **Access Tokens** → **Create new token** → choose **Write** → name it `github-deploy` → **Create token**. Copy it (starts with `hf_`).

✅ Save it in your private note as `HF_TOKEN`.

💡 GitHub will use this token to upload your code to the Space. "Write" permission is needed because it changes files in the Space.

---

## Part 5: Connect GitHub to Hugging Face

**What:** a *GitHub Action* is a small robot that runs on GitHub's servers when something happens, here: when you push code. **Why:** you edit code in one place (GitHub), and the live app updates itself. **Where:** `.github/workflows/deploy-to-huggingface.yml`.

### Step 5.1: Add the token as a GitHub secret

🛠️ Open https://github.com/dharanig977/sf-knowledge-chatbot → **Settings** → **Secrets and variables** → **Actions**.

- On the **Secrets** tab, click **New repository secret**:
  - **Name:** `HF_TOKEN`
  - **Secret:** your `hf_...` token
  - **Add secret**

### Step 5.2: Tell it which Space to deploy to

🛠️ Same page, **Variables** tab → **New repository variable**:
- **Name:** `HF_SPACE`
- **Value:** `<your-hf-username>/sf-knowledge-chatbot`
- **Add variable**

💡 *Secrets* are hidden after you save them (good for tokens). *Variables* are visible (fine for a Space name).

### Step 5.3: Run the deployment

🛠️ Go to the repo's **Actions** tab → **Deploy to Hugging Face Space** → **Run workflow** → **Run workflow**.

✅ **You should see:** a yellow dot that turns into a green ✓ after about 30 seconds. From now on, every push to `main` redeploys automatically.

Go back to your Space. It now shows **Building**.

---

## Part 6: Add your secrets and start the app

**What:** Space *secrets and variables* are the online version of a `.env` file. **Why:** the app needs your Groq key and database address, but these must never be stored in GitHub. **Where:** `app/config.py` reads them as settings when the app starts.

### Step 6.1: Add the settings

🛠️ In your Space → **Settings** → scroll to **Variables and secrets**.

Click **New secret** for each of these (secrets are hidden):

| Name | Value |
|---|---|
| `GROQ_API_KEY` | your `gsk_...` key |
| `DATABASE_URL` | your Neon connection string |

Click **New variable** for each of these (variables are visible; all have sensible defaults, so these are optional but make the setup clear):

| Name | Value |
|---|---|
| `LLM_PROVIDER` | `groq` |
| `GROQ_MODEL` | `llama-3.1-8b-instant` |
| `EMBEDDING_PROVIDER` | `fastembed` |
| `VECTOR_DB` | `postgres` |

### Step 6.2: Restart and watch the logs

🛠️ At the top of the Space, click the **⋮** menu → **Restart Space** (or **Factory rebuild** if it's still building). Then click **Logs**.

✅ **You should see**, in the **Build** logs, the libraries installing and the embedding model downloading. Then in the **Container** logs:

```
INFO:     Waiting for application startup.
📥 Database is empty, loading the knowledge base (AUTO_INGEST=true)...
📚 Found 50 articles in /home/user/app/knowledge_base
🗄️  Using database: postgres
  [ 1/50] KB-BEN-001  11 chunks  Medical, Dental and Vision Plans
  ...
  [50/50] KB-TRV-005  13 chunks  Relocation Assistance

✅ Done: {'database': 'postgres', 'articles': 50, 'chunks': 535}  in 60s
✅ Connected to postgres: {'database': 'postgres', 'articles': 50, 'chunks': 535}
INFO:     Uvicorn running on http://0.0.0.0:7860
```

The status at the top turns green: **Running**.

💡 **What's happening:** this first start is the *ingestion* step (`ingest_all()` in `scripts/ingest.py`). For each article the app:

1. **Reads** the Markdown file. The block between `---` lines at the top (*front matter*) holds the metadata: ID, title, directory.
2. **Saves** the full article in the `kb_articles` table. The portal reads articles from here.
3. **Splits** it into *chunks* of about 1,000 characters, first by headings, then by size, with a 150-character *overlap* so no sentence is lost at a boundary. The title goes on top of every chunk.
4. **Embeds** each chunk with nomic-embed-text, producing 768 numbers.
5. **Saves** chunk text and vector in the `kb_chunks` table.

On the next restart the database already has data, so this step is skipped and the app starts in seconds.

**Why chunks?** Smaller pieces give more precise search results, and the LLM only needs the 4 best pieces, not 50 whole articles.

---

## Part 7: Use the portal and the chatbot

### Step 7.1: Open the app

🛠️ Click the **App** tab in your Space, or open `https://<your-hf-username>-sf-knowledge-chatbot.hf.space` in a new browser tab (the full-screen view looks better for demos).

✅ **You should see:** the *SF Learning Hub* with a dark top bar, 10 directories on the left, 10 tiles, and an **Ask Hub Assistant** button at the bottom right.

### Step 7.2: Browse

- Click **Payroll** → **Understanding Your Payslip**. That full article was read from Neon.
- Type `phish` in the top search box to jump to the phishing article.

### Step 7.3: Chat

Click **💬 Ask Hub Assistant** and try:

| # | Ask | What it shows |
|---|---|---|
| 1 | `How many vacation days do I get?` | Correct answer (15 / 20 / 25 days by years of service) with a clickable `KB-TOF-001` citation. Compare with Step 2.2! |
| 2 | `And how many can I carry over?` | **Chat memory**: it knows "how many" means vacation days. Look for "🔎 Searched for: ..." under the answer |
| 3 | Set **Search in → Travel and Expenses**, then `What's the hotel limit in New York?` | **Directory filter**: $350 per night, sources only from Travel |
| 4 | `What is Nimbus Peak's stock price?` | **Guardrail**: "I couldn't find that in the knowledge base" instead of a made-up answer |

💡 **What's happening with memory:** follow-up 2 never mentions vacation. Before searching, the app asks the LLM to rewrite it as a standalone question using the chat history (`CONDENSE_PROMPT` in `app/rag.py`). Without that step, the database search would have no idea what "how many" refers to.

💡 **What's happening with the guardrail:** two safety nets stop the bot from *hallucinating*:
1. Chunks scoring below `MIN_SCORE` (0.40) are thrown away. If nothing is left, the app answers "not found" without even calling the LLM.
2. The prompt rule: *"Answer ONLY using the CONTEXT... Do not guess."*

### Step 7.4: Explore the API

Open `https://<your-hf-username>-sf-knowledge-chatbot.hf.space/docs`. FastAPI generates this page automatically. Try `GET /api/health`: it shows which LLM, embedding model and database are in use, and how many articles and chunks are loaded.

---

## Part 8: Look inside the database

🛠️ In Neon, open your project → **SQL Editor**, and run:

```sql
-- the 50 articles (full body in a TEXT column, like NCLOB in HANA)
SELECT article_id, title, directory, word_count FROM kb_articles ORDER BY article_id;

-- the chunks, and the size of each vector
SELECT chunk_id, left(content, 60) AS preview, vector_dims(embedding) AS dims
FROM kb_chunks LIMIT 5;

-- vector search in plain SQL: the 5 chunks most similar to one vacation chunk
SELECT c.chunk_id, c.title,
       round((1 - (c.embedding <=> ref.embedding))::numeric, 3) AS similarity
FROM kb_chunks c, (SELECT embedding FROM kb_chunks WHERE chunk_id = 'KB-TOF-001#1') ref
ORDER BY c.embedding <=> ref.embedding
LIMIT 5;
```

✅ **You should see:** 50 articles, `768` as the vector size, and in the last query, chunks about time off at the top.

💡 `<=>` is pgvector's **cosine distance** operator (0 = same meaning). `1 - distance` gives **cosine similarity** (1 = same meaning). The last query is exactly what the chatbot does for every question, except it compares against the question's vector.

---

## Part 9: How the code works

You can read every file right on GitHub. Click through as you read.

### The journey of one question

Follow *"And how many can I carry over?"* (asked after a vacation question):

```
web/app.js  sendQuestion()
   │  POST /api/chat/stream  {question, session_id, directory}
   ▼
app/main.py  chat_stream()            ← checks the directory name, starts streaming
   ▼
app/rag.py  KnowledgeChatbot.stream()
   ├─ _recent(session_id)             ← last 6 Q&A pairs (chat memory)
   ├─ _standalone()  CONDENSE_PROMPT | llm   → "How many vacation days can I carry over?"   (Groq)
   ├─ _retrieve()    KnowledgeBaseRetriever
   │     ├─ embeddings.embed_query("search_query: ...")   → 768 numbers   (FastEmbed, in the app)
   │     └─ store.search(vector, k=4, directory)          → top 4 chunks  (Neon or HANA)
   ├─ yield {"type": "sources", ...}  ← the UI shows sources first
   ├─ ANSWER_PROMPT | llm | StrOutputParser   .stream(...)                                      (Groq)
   │     yield {"type": "token", "text": "..."}   ← word by word
   └─ _remember()                     ← save the question and answer into memory
```

### File by file

| File | What it does |
|---|---|
| `app/config.py` | One `Settings` class. Every value can be overridden by a Space variable/secret or a `.env` line (for example `TOP_K=6`) |
| `app/knowledge.py` | The 10 `DIRECTORIES` and `load_articles()`, which splits each file into YAML metadata and body |
| `app/embeddings.py` | A 20-line LangChain wrapper around FastEmbed, so the embedding model runs inside the app |
| `app/rag.py` | The RAG logic: `get_llm()` (Groq or Ollama), `get_embeddings()` (FastEmbed or Ollama), the retriever, the prompts, memory |
| `app/db/base.py` | The `VectorStore` *contract*: 7 methods any database must provide |
| `app/db/__init__.py` | `get_store()` reads `VECTOR_DB` and returns the HANA or Postgres version |
| `app/db/postgres_store.py` | Postgres + pgvector (Neon, Supabase or local Docker). See `search()` |
| `app/db/hana_store.py` | SAP HANA Cloud (`REAL_VECTOR`, `COSINE_SIMILARITY`, `NCLOB`). Same methods, HANA SQL |
| `app/main.py` | FastAPI routes; on start-up it auto-loads the articles if the database is empty |
| `scripts/ingest.py` | Split, embed, store (Part 6) |
| `web/app.js` | Portal pages, search box, and the chat widget that reads the streamed answer |
| `Dockerfile` | How Hugging Face builds and starts the app |
| `.github/workflows/deploy-to-huggingface.yml` | Copies the repo to your Space on every push |

### The LangChain pieces

- `KnowledgeBaseRetriever` extends LangChain's `BaseRetriever`: `.invoke(question)` returns `Document` objects.
- `ChatPromptTemplate` with `MessagesPlaceholder("history")` is where chat memory is inserted into the prompt.
- `prompt | llm | StrOutputParser()` is *LCEL*: the `|` pipe passes one step's output to the next, like a production line.
- `ChatGroq` and `ChatOllama` are interchangeable: the rest of the code doesn't care which one `get_llm()` returns. That's why switching from your laptop to the cloud needed no changes to the RAG logic.

### The prompt (the most important 10 lines)

Open `ANSWER_PROMPT` in `app/rag.py`:

| Rule | Why |
|---|---|
| "Answer ONLY using the CONTEXT" | Prevents made-up answers |
| "If the context does not contain the answer, say: ..." | Gives the model a safe way out |
| "cite the article ID in square brackets" | Makes answers checkable; the UI turns them into links |
| "Be concise... bullet points" | Readable answers in a small chat window |

`LLM_TEMPERATURE=0.1` keeps answers focused and factual.

---

## Part 10: Experiments to learn faster

You can do all of these in the browser.

**Change a setting:** Space → Settings → Variables → add or edit the variable → the Space restarts by itself.

| # | Experiment | What you'll learn |
|---|---|---|
| 1 | `TOP_K=1`, then `TOP_K=8` | Too few chunks = missing facts; too many = more noise |
| 2 | `MIN_SCORE=0.7` | Too strict = "not found" for valid questions |
| 3 | `LLM_TEMPERATURE=0.9` | Answers become chattier and less reliable |
| 4 | `GROQ_MODEL=llama-3.3-70b-versatile` | A bigger model: better reasoning, fewer free requests per day |

**Change the knowledge (shows why RAG beats fine-tuning):**

5. On GitHub, open `knowledge_base/time-off/KB-TOF-001-vacation-policy.md`, click the ✏️ pencil, change **15 days** to **18 days**, and click **Commit changes**.
6. The GitHub Action redeploys the Space automatically (watch the **Actions** tab).
7. Reload the knowledge: add the variable `AUTO_INGEST=true` (it's on by default), then in Neon's SQL Editor run `DROP TABLE kb_chunks; DROP TABLE kb_articles;` and restart the Space. It reloads all 50 articles in about a minute.
8. Ask *"How many vacation days do I get?"* again: **18 days**. No retraining, just new pages in the open book.

**Add an article:** on GitHub, open `knowledge_base/time-off/` → **Add file → Create new file** → name it `KB-TOF-006-volunteer-leave.md`, copy the front matter format from another article (new `id: KB-TOF-006`), write the body, commit, and reload as in step 7.

---

## Part 11: Switch to SAP HANA Cloud

The same app can use SAP HANA Cloud's vector engine instead of Neon. It's the most "SAP-native" setup: articles in an `NCLOB` column, vectors in a `REAL_VECTOR(768)` column, searched with `COSINE_SIMILARITY`.

1. Create a free HANA Cloud instance by following [docs/HANA_SETUP.md](docs/HANA_SETUP.md). In **Connections**, choose **Allow all IP addresses**, because Hugging Face's servers need to reach it.
2. In your Space → Settings → Variables and secrets:
   - Change the variable `VECTOR_DB` to `hana`
   - Add variables `HANA_HOST` (the SQL endpoint, without `:443`) and `HANA_USER` (`DBADMIN`)
   - Add the secret `HANA_PASSWORD`
3. The Space restarts, finds an empty HANA database, and loads the 50 articles into `KB_ARTICLES` and `KB_CHUNKS`.
4. Check `/api/health`: it now says `"vector_db": "hana"`.

⚠️ HANA Cloud trial instances **stop every night**. Start yours in HANA Cloud Central before using it, or switch `VECTOR_DB` back to `postgres` for a demo that always works.

Compare `search()` in `app/db/hana_store.py` and `app/db/postgres_store.py`: the same job in two SQL dialects. Because both follow the contract in `app/db/base.py`, switching databases is one setting.

> Want to run everything on your own laptop instead (Ollama + Docker)? See [docs/LOCAL_SETUP.md](docs/LOCAL_SETUP.md).

---

## Part 12: Troubleshooting

Always look at the Space's **Logs** first (Build tab for install problems, Container tab for runtime errors).

| Problem | Fix |
|---|---|
| GitHub Action fails at "Push to Hugging Face" with 401/403 | `HF_TOKEN` is wrong or doesn't have **Write** permission. Create a new Write token and update the secret |
| GitHub Action is skipped | The `HF_SPACE` variable is missing. Add it under Settings → Secrets and variables → Actions → **Variables** |
| Space stuck on "Building" or shows "Build error" | Read the Build logs. Try ⋮ → **Factory rebuild** |
| Logs: `GROQ_API_KEY is empty` | Add the `GROQ_API_KEY` secret in the Space settings (not in GitHub) |
| Logs: `connection ... failed` / `password authentication failed` | Re-copy `DATABASE_URL` from Neon's **Connect** button; it must end with `sslmode=require` |
| Chat says "Something went wrong" with `401` | Groq key revoked or mistyped. Create a new key |
| Chat says "Something went wrong" with `429` / rate limit | You hit Groq's free per-minute limit. Wait a minute, or use `llama-3.1-8b-instant` (higher limits) |
| App says "Could not load the portal" | Check the Container logs. Usually the database secret is wrong |
| The Space shows "Sleeping" | Free Spaces sleep after about 48 hours without visitors. Open it and wait 1 to 2 minutes for it to wake |
| First answer after a while is slow | Neon pauses idle databases after a few minutes; the first query wakes it (about a second). The Space may also be waking up |
| Answer says "couldn't find" for a valid question | Set `MIN_SCORE=0.35` or `TOP_K=6` |
| HANA: connection timeout | The HANA instance is stopped (it stops every night), or "Allow all IP addresses" isn't set |
| `expected 768 dimensions` error | You changed the embedding model. Set `EMBEDDING_DIM` to its size and reload the articles (drop the tables and restart) |

---

## Part 13: What's next

You've built a production-shaped RAG system, deployed online for free. Next steps (also in the README):

1. **Hybrid search**: vector + keyword search together, so exact codes like "W-2" always match.
2. **Re-ranking**: fetch 20 chunks, let a re-ranker model choose the best 4.
3. **Agentic RAG with LangGraph**: an agent that can search again, call SuccessFactors APIs (for example, "what's *my* leave balance?") or open a ticket.
4. **Fine-tuning (LoRA)**: teach the company's tone, combined with RAG for facts.
5. **Enterprise LLM hosting**: swap Groq for Amazon Bedrock, Azure OpenAI or SAP Generative AI Hub by changing `get_llm()`.
6. **Production**: single sign-on, permissions per directory, saved chat history, automatic evaluation, deployment on SAP BTP with SAP AI Core.

Now head to **[DEMO_SCRIPT.md](DEMO_SCRIPT.md)** to rehearse your demo. 🚀

After the demo, learn every concept by doing it yourself in **[LABS.md](LABS.md)**.
