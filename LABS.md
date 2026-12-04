# 🧪 Hands-On Labs: Learn Every Concept by Doing It Yourself

These labs take you through every idea inside this project, **one concept at a time, in the order you'd build it**. You type and run every exercise yourself. The project is your playground.

**Where you run them:** [Google Colab](https://colab.research.google.com), a free Python notebook in your browser. Nothing gets installed on your computer.

Each lab has the same shape:

| Section | What it gives you |
|---|---|
| 💡 **In plain words** | The idea, explained simply |
| 🎯 **Why this project needs it** | Where it fits in the chatbot |
| 📍 **Where it lives** | The exact file and function in the code |
| 🛠️ **Exercise** | Code you type and run in Colab |
| ✅ **Expected output** | What you should see (AI answers vary a little each run, so match the idea, not the exact words) |
| 🔁 **Try changing this** | A challenge to do on your own |

Some exercises have a 🙈 **Hint** you can open if you're stuck. Try first, then peek.

---

## 🗺️ The labs (in build order)

| # | Lab | Concept | Time |
|---|---|---|---|
| 0 | [Set up your Colab lab](#lab-0-set-up-your-colab-lab) | Notebook, secrets | 10 min |
| 1 | [Python you'll see in this project](#lab-1-python-youll-see-in-this-project) | Python | 20 min |
| 2 | [APIs](#lab-2-apis) | REST, JSON, FastAPI, Groq API | 30 min |
| 3 | [Data cleansing](#lab-3-data-cleansing) | Cleaning text before AI sees it | 20 min |
| 4 | [Chunking](#lab-4-chunking) | Splitting articles, size and overlap | 20 min |
| 5 | [Tokenization](#lab-5-tokenization) | Tokens, context windows, limits | 20 min |
| 6 | [Embeddings](#lab-6-embeddings) | Text → numbers → meaning | 20 min |
| 7 | [Vector database (pgvector on Neon)](#lab-7-vector-database-pgvector-on-neon) | Storing and searching vectors | 25 min |
| 8 | [RAG end to end, by hand](#lab-8-rag-end-to-end-by-hand) | Retrieve → augment → generate | 25 min |
| 9 | [LangChain: where and why](#lab-9-langchain-where-and-why) | Prompts, chains, retrievers | 25 min |
| 10 | [LangGraph (optional)](#lab-10-langgraph-optional) | Agents as graphs, routing | 30 min |
| 11 | [Parameters](#lab-11-parameters) | temperature, top_k, chunk_size, max_tokens | 20 min |
| 12 | [Ollama vs Groq vs AWS Bedrock](#lab-12-ollama-vs-groq-vs-aws-bedrock) | Swapping the LLM provider | 20 min |
| 13 | [Docker](#lab-13-docker) | Containers, the Dockerfile | 20 min |
| 🏆 | [Capstone](#-capstone) | Put it all together | 45 min |

Do one or two labs a day. By the end, you can explain (and change) every part of the chatbot.

---

## Lab 0: Set up your Colab lab

💡 **In plain words:** Google Colab gives you a free computer in the cloud that runs Python in a *notebook*. A notebook is a page of **cells**: you type code in a cell and press ▶️ (or `Shift + Enter`) to run it. Lines starting with `!` run terminal commands instead of Python.

🎯 **Why:** you can run the real project code without installing anything.

### 🛠️ Exercise

1. Go to https://colab.research.google.com → **New notebook**. Rename it `SF Chatbot Labs` (click the title).
2. **Store your secrets safely:** click the 🔑 **key icon** on the left sidebar → **Add new secret** twice:
   - `GROQ_API_KEY` = your `gsk_...` key (from https://console.groq.com/keys)
   - `DATABASE_URL` = your Neon connection string (Neon console → **sf-knowledge-chatbot** → **Connect**)

   Turn on **Notebook access** for both.
3. In the first cell, type and run:

```python
!git clone https://github.com/dharanig977/sf-knowledge-chatbot.git
%cd sf-knowledge-chatbot
!pip install -q -r requirements.txt tiktoken langgraph
```

4. In a new cell, type and run:

```python
import os
from google.colab import userdata

os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")
os.environ["DATABASE_URL"] = userdata.get("DATABASE_URL")
os.environ["AUTO_INGEST"] = "false"

from app.config import settings
print("LLM:", settings.llm_provider, settings.groq_model)
print("Embeddings:", settings.embedding_provider)
print("Database:", settings.vector_db, "| URL set:", bool(settings.database_url))
```

### ✅ Expected output

```
LLM: groq llama-3.1-8b-instant
Embeddings: fastembed
Database: postgres | URL set: True
```

> ⚠️ **Every time you reopen the notebook**, Colab gives you a fresh computer. Run the two setup cells again (clone + install, then secrets).

> ⚠️ **Shared database:** the labs use the same Neon database as your live app. If a lab changes the data, the last cell of Lab 7 shows how to restore it.

### 🔁 Try changing this

Print `settings.top_k`, `settings.chunk_size` and `settings.min_score`. These are the "knobs" you'll play with in Lab 11. Where do the default values come from? (Open `app/config.py` on GitHub.)

---

## Lab 1: Python you'll see in this project

💡 **In plain words:** Python is the programming language the whole backend is written in. You only need a handful of features to read this project: **variables, lists, dictionaries, loops, functions, classes, imports and f-strings**.

🎯 **Why:** every AI library we use (LangChain, FastAPI, FastEmbed, the database drivers) is a Python library.

📍 **Where:** `app/knowledge.py` is the friendliest file to start with. `load_articles()` returns a **list** of **dictionaries**, one per article.

### 🛠️ Exercise

```python
from app.knowledge import load_articles, DIRECTORIES

articles = load_articles()                 # a list
print(type(articles), len(articles))

first = articles[0]                        # a dictionary
print(first.keys())
print(f"{first['id']} | {first['title']} | {first['directory']} | {first['word_count']} words")

# a loop + a dictionary to count articles per directory
counts = {}
for a in articles:
    counts[a["directory"]] = counts.get(a["directory"], 0) + 1
print(counts)
```

### ✅ Expected output

```
<class 'list'> 50
dict_keys(['id', 'title', 'directory', 'directory_slug', 'summary', 'tags', 'owner', 'last_updated', 'word_count', 'body'])
KB-BEN-001 | Medical, Dental and Vision Plans | Benefits | ... words
{'Benefits': 5, 'Compliance': 5, 'HR Policies': 5, ...}
```

**Python ideas you just used:**

| Feature | Example above | Seen in the project |
|---|---|---|
| import | `from app.knowledge import load_articles` | top of every file |
| list | `articles`, `articles[0]` | lists of chunks, sources |
| dictionary | `first['title']` | article and chunk records |
| f-string | `f"{first['id']} ..."` | every `print` and SQL builder |
| for loop | `for a in articles:` | `ingest_all()` |
| function | `load_articles()` | everywhere |
| class | `settings` is an instance of the `Settings` class | `KnowledgeChatbot`, `PostgresStore` |

### 🔁 Try changing this

1. Find the **shortest** and the **longest** article by `word_count`. (Hint: `min(articles, key=lambda a: a["word_count"])`)
2. Print the titles of all 5 **Payroll** articles using a *list comprehension*: `[a["title"] for a in articles if ...]`.
3. Open `app/config.py` on GitHub. Can you explain why `Settings` is a **class**, and `settings` (lowercase) is one **object** made from it?

<details><summary>🙈 Hint for 1</summary>

The shortest is `KB-BEN-005` and the longest is `KB-BEN-003`. Use `max(...)` the same way as `min(...)`.
</details>

---

## Lab 2: APIs

💡 **In plain words:** an **API** (Application Programming Interface) is a menu that one program offers to other programs. A *REST API* works over the web: you send a **request** to a **URL** with a **method** (`GET` = read, `POST` = send data), often with **JSON** data, and you get a **response**, usually JSON, plus a **status code** (`200` OK, `401` not allowed, `404` not found, `429` too many requests).

🎯 **Why:** our project is full of APIs:
- The **browser** calls **our** API (`/api/chat`) to ask questions.
- **Our** app calls **Groq's** API to run Llama 3.1.
- **Our** app talks to **Neon** (a database protocol, very similar idea).

📍 **Where:** `app/main.py` defines our endpoints with FastAPI. `get_llm()` in `app/rag.py` calls Groq through LangChain.

### 🛠️ Exercise 2A: call YOUR app's API

Replace the URL with your own Space URL (once it's deployed):

```python
import requests

BASE = "https://<your-hf-username>-sf-knowledge-chatbot.hf.space"

r = requests.get(f"{BASE}/api/health")
print(r.status_code)
print(r.json())

r = requests.post(f"{BASE}/api/chat", json={
    "question": "When is payday?",
    "session_id": "lab2",
    "directory": "Payroll",
})
data = r.json()
print(data["answer"])
print([s["article_id"] for s in data["sources"]])
```

### ✅ Expected output

```
200
{'vector_db': 'postgres', 'llm_provider': 'groq', 'llm': 'llama-3.1-8b-instant', ..., 'db': {'articles': 50, 'chunks': 535}}
You are paid twice a month: on the 15th and on the last business day of the month [KB-PAY-001] ...
['KB-PAY-001', ...]
```

### 🛠️ Exercise 2B: call GROQ's API directly (no LangChain)

This is the "raw" call that LangChain does for you behind the scenes:

```python
import os, requests

resp = requests.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
    json={
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": "You are a helpful HR assistant."},
            {"role": "user", "content": "Explain what a payslip is in one sentence."},
        ],
        "temperature": 0.1,
    },
)
print(resp.status_code)
body = resp.json()
print(body["choices"][0]["message"]["content"])
print(body["usage"])
```

### ✅ Expected output

```
200
A payslip is a document from your employer that shows your earnings, deductions and net pay for a pay period.
{'prompt_tokens': 30, 'completion_tokens': 25, 'total_tokens': 55, ...}
```

Notice `usage`: Groq counts **tokens**. You'll learn what those are in Lab 5.

### 🛠️ Exercise 2C: read our endpoints

Open `https://<your-space>.hf.space/docs` in your browser. FastAPI builds this page automatically from `app/main.py`. Expand `POST /api/chat` → **Try it out**.

Then open `app/main.py` on GitHub and find:
- `@app.get("/api/directories")`: the **decorator** that connects a URL to a Python function
- `class ChatRequest(BaseModel)`: describes the JSON the endpoint accepts. FastAPI rejects bad requests automatically (try sending `"directory": "Nope"` from the docs page and look at the error)

### 🔁 Try changing this

1. In 2B, change `"Authorization"` to a wrong key. Which **status code** do you get?
2. In 2A, call `GET {BASE}/api/articles?directory=Benefits` and print just the titles.
3. **Build your own endpoint:** on GitHub, edit `app/main.py` and add an endpoint `GET /api/stats` that returns the number of articles per directory (reuse the code from `directories()`). Commit → the GitHub Action redeploys → test it at `/docs`.

<details><summary>🙈 Hint for 3</summary>

```python
@app.get("/api/stats")
def stats():
    ...  # build a dict like {"Payroll": 5, ...} from bot().store.list_articles()
```
</details>

---

## Lab 3: Data cleansing

💡 **In plain words:** real documents are messy: formatting symbols, table borders, extra spaces, repeated footers, broken characters. **Cleansing** removes the noise so the AI focuses on meaning. Garbage in, garbage out.

🎯 **Why:** every character you keep is stored, embedded, searched and sent to the LLM (which costs tokens). Noise like `|---|---|` or `**` wastes space and can confuse search.

📍 **Where:** `parse_article()` in `app/knowledge.py` already does the basic cleaning: it separates the YAML header from the body and trims whitespace. There is **no** deeper cleaning yet. That's your job in this lab.

### 🛠️ Exercise

First, look at what "dirty" looks like:

```python
from app.knowledge import load_articles

articles = load_articles()
a = next(x for x in articles if x["id"] == "KB-PAY-001")
print(a["body"][2500:3300])        # a slice that contains a Markdown table
print("bold markers:", a["body"].count("**"), "| pipes:", a["body"].count("|"))
```

Now write your own cleaning function. Fill in the `TODO`s:

```python
import re

def clean_text(text: str) -> str:
    # 1. Remove bold markers:  **Payday** -> Payday
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    # 2. TODO: remove table separator lines like |---|---|
    # 3. TODO: replace the remaining "|" characters with a space
    # 4. TODO: collapse repeated spaces into one space
    # 5. TODO: collapse 3+ blank lines into one blank line
    return text.strip()

cleaned = clean_text(a["body"])
print(len(a["body"]), "->", len(cleaned), "characters")
print(cleaned[2500:3300])
```

<details><summary>🙈 Hint</summary>

```python
text = re.sub(r"^\|?[\s:\-|]+\|?$", "", text, flags=re.M)   # 2
text = text.replace("|", " ")                                 # 3
text = re.sub(r"[ \t]+", " ", text)                           # 4
text = re.sub(r"\n{3,}", "\n\n", text)                        # 5
```
</details>

### ✅ Expected output

```
4564 -> about 4445 characters
```

and the table now reads as plain lines of text, without `|` and `---`.

### 🔁 Try changing this

1. Run `clean_text` on **all 50** articles. How many characters did you save in total?
2. Should we keep `#` headings? (Look at Lab 4 first: the splitter **uses** them to split by section. Removing them changes chunking.)
3. Every article ends with a "## Questions" contact section. Is that useful for search, or noise? Write a rule to remove it, then decide after Lab 8 whether answers got better or worse.
4. **Plug it in:** in `scripts/ingest.py`, `split_article()` uses `article["body"]`. Change it to `clean_text(article["body"])` in your Colab copy and re-run Lab 4.

---

## Lab 4: Chunking

💡 **In plain words:** **chunking** means cutting long documents into small pieces ("chunks"). Two numbers control it:
- **chunk_size**: the maximum length of a piece (in characters here)
- **chunk_overlap**: how many characters neighbouring pieces share, so a sentence cut at the edge still appears whole in one of them

🎯 **Why:** search works better on small, focused pieces, and the LLM only needs the few best pieces, not whole articles. Too small and a chunk loses context; too big and it mixes topics.

📍 **Where:** `split_article()` in `scripts/ingest.py`. It splits in **two passes**:
1. `MarkdownHeaderTextSplitter`: cut at `#`, `##`, `###` headings, so each section stays together
2. `RecursiveCharacterTextSplitter`: if a section is still longer than `chunk_size`, cut it at paragraph → line → sentence → word boundaries

It also adds the article title to the top of every chunk.

### 🛠️ Exercise

```python
from app.config import settings
from app.knowledge import load_articles
from scripts.ingest import split_article

articles = load_articles()
a = next(x for x in articles if x["id"] == "KB-TOF-001")

for size, overlap in [(300, 0), (1000, 150), (2000, 200)]:
    settings.chunk_size, settings.chunk_overlap = size, overlap
    chunks = split_article(a)
    print(f"size={size:5} overlap={overlap:4} -> {len(chunks):2} chunks, longest {max(len(c) for c in chunks)} chars")

settings.chunk_size, settings.chunk_overlap = 1000, 150   # back to the defaults
chunks = split_article(a)
for i, c in enumerate(chunks[:3]):
    print(f"\n--- chunk {i} ({len(c)} chars) ---\n{c[:300]}")
```

### ✅ Expected output

```
size=  300 overlap=   0 -> 23 chunks, longest 337 chars
size= 1000 overlap= 150 -> 10 chunks, longest 1004 chars
size= 2000 overlap= 200 -> 10 chunks, longest 1004 chars

--- chunk 0 (... chars) ---
Vacation Policy and Accrual (Time Off)
# Vacation Policy and Accrual
...
```

🤔 **Why do 1000 and 2000 give the same result?** Because the **heading split happens first**, and every section in this article is already shorter than 1,000 characters. The size limit only kicks in for long sections. That's the benefit of splitting by structure first.

### 🔁 Try changing this

1. Count the total chunks for **all 50** articles at sizes 300, 500, 1000. (The default gives **535**.)
2. Set `chunk_size=200, chunk_overlap=100`, print two neighbouring chunks, and find the overlapping text.
3. In `split_article()`, remove the `MarkdownHeaderTextSplitter` step (use only the size splitter on the whole body). How do the chunks change at size 2000?
4. Why do we add the **title** to every chunk? (Think: a chunk that only says *"you must submit within 30 days"*. Within 30 days of what?)

---

## Lab 5: Tokenization

💡 **In plain words:** LLMs don't read letters or whole words. They read **tokens**: common word pieces. *"payslip"* might be `pay` + `slip`. Roughly **1 token ≈ 4 characters ≈ ¾ of a word** in English. Every model has a **context window**: the maximum number of tokens it can read and write at once.

🎯 **Why:** tokens decide three things in our project:
- **Limits:** the prompt (rules + chunks + history + question) must fit in the context window.
- **Free-tier quotas:** Groq's free tier limits **tokens per minute**.
- **Speed and cost:** more tokens = slower (and, on paid services, more expensive).

📍 **Where:** `max_tokens=800` in `get_llm()` (`app/rag.py`) caps the answer length. `TOP_K=4` and `CHUNK_SIZE=1000` together control how many tokens of context we send (about 4 × 250 = 1,000 tokens).

### 🛠️ Exercise

`tiktoken` is OpenAI's tokenizer. Llama uses a different one, but the counts are close enough to learn with:

```python
import tiktoken
enc = tiktoken.get_encoding("cl100k_base")

for text in ["payday", "payslip", "Nimbus Peak Industries", "KB-PAY-001", "Wie viele Urlaubstage habe ich?"]:
    ids = enc.encode(text)
    print(f"{text!r:35} -> {len(ids)} tokens: {[enc.decode([i]) for i in ids]}")

from app.knowledge import load_articles
articles = load_articles()
total_tokens = sum(len(enc.encode(a["body"])) for a in articles)
total_words = sum(a["word_count"] for a in articles)
print(f"\nAll 50 articles: {total_words} words, about {total_tokens} tokens")
```

### ✅ Expected output

```
'payday'                            -> 2 tokens: ['pay', 'day']
...
All 50 articles: 38053 words, about 50000 tokens
```

(Exact numbers depend on the tokenizer.)

Now get the **real** Llama token count from Groq:

```python
from app.rag import get_llm
reply = get_llm().invoke("In one sentence, what is a 401(k)?")
print(reply.content)
print(reply.usage_metadata)
```

✅ You'll see something like `{'input_tokens': 20, 'output_tokens': 30, 'total_tokens': 50}`.

### 🔁 Try changing this

1. All 50 articles are about 50,000 tokens. Could we skip RAG and paste **everything** into every prompt? Look up Llama 3.1's context window size (128K tokens) and Groq's free tokens-per-minute limit. Why is RAG still the better design?
2. Estimate the tokens for one chatbot request: 4 chunks of 1,000 characters + rules + a question. Then check it: in Lab 8, print `reply.usage_metadata`.
3. Which uses more tokens: English or another language you speak? Try the same sentence in both.

---

## Lab 6: Embeddings

💡 **In plain words:** an **embedding** turns text into a list of numbers (a **vector**) that captures its **meaning**. Our model, *nomic-embed-text*, gives **768 numbers** per text. Texts with similar meaning get similar vectors, even with different words: *"When do I get paid?"* lands close to *"Pay Schedule and Payroll Calendar"*. We measure closeness with **cosine similarity** (1 = same meaning, near 0 = unrelated).

🎯 **Why:** this is how the chatbot finds the right article without needing exact keywords.

📍 **Where:** `app/embeddings.py` (the FastEmbed wrapper) and `get_embeddings()` in `app/rag.py`. The prefixes `DOC_PREFIX = "search_document: "` and `QUERY_PREFIX = "search_query: "` are special instructions this model was trained with.

### 🛠️ Exercise

```python
import math
from app.rag import get_embeddings, DOC_PREFIX, QUERY_PREFIX

emb = get_embeddings()     # downloads the model the first time (~130 MB)

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

q = emb.embed_query(QUERY_PREFIX + "When do I get paid?")
print("vector length:", len(q), "| first 5 numbers:", [round(x, 3) for x in q[:5]])

docs = [
    "Pay Schedule: employees are paid on the 15th and the last business day of each month.",
    "Vacation: new employees receive 15 days of vacation per year.",
    "Phishing: use the Report Phish button to report suspicious emails.",
]
for d in docs:
    v = emb.embed_documents([DOC_PREFIX + d])[0]
    print(f"{cosine(q, v):.3f}  {d[:60]}")
```

### ✅ Expected output

```
vector length: 768 | first 5 numbers: [0.012, -0.034, ...]
0.7xx  Pay Schedule: employees are paid on the 15th and ...
0.4xx  Vacation: new employees receive 15 days ...
0.3xx  Phishing: use the Report Phish button ...
```

The pay sentence wins, though the question never says "pay schedule" or "15th".

### 🔁 Try changing this

1. Ask *"How much time off do I get?"*. Which sentence wins now? It shares no words with "Vacation: ... 15 days"!
2. Remove the prefixes (`QUERY_PREFIX`, `DOC_PREFIX`) and compare the scores. Do they change?
3. Try a question in another language. Does the right sentence still win? (This model is mostly trained on English.)
4. Why do we use `MIN_SCORE = 0.40` in the app? Look at your scores and decide where you'd put the line between "relevant" and "unrelated".

---

## Lab 7: Vector database (pgvector on Neon)

💡 **In plain words:** a **vector database** stores vectors and quickly finds the ones most similar to a query vector. **PostgreSQL** is a popular free database; **pgvector** adds a `vector(768)` column type and the `<=>` operator (cosine **distance**: 0 = same meaning). **Neon** runs Postgres for us in the cloud. **SAP HANA Cloud** does the same job with `REAL_VECTOR(768)` and `COSINE_SIMILARITY()`.

🎯 **Why:** comparing a question against 535 chunks one by one in Python (like Lab 6) is fine for a demo, but a database does it faster, stores everything permanently, and can filter (for example `WHERE directory = 'Payroll'`).

📍 **Where:** `app/db/postgres_store.py`: `create_schema()` (the tables) and `search()` (the query). Compare it with `search()` in `app/db/hana_store.py`. Both follow the contract in `app/db/base.py`.

### 🛠️ Exercise 7A: look at the tables with SQL

In the **Neon console → SQL Editor**, run (after your Space has started once and loaded the data):

```sql
SELECT directory, COUNT(*) AS chunks
FROM kb_chunks
GROUP BY directory
ORDER BY chunks DESC;
```

✅ 10 rows, one per directory, adding up to 535.

### 🛠️ Exercise 7B: vector search from Python

```python
from app.db import get_store
from app.rag import get_embeddings, QUERY_PREFIX

store = get_store()
print(store.stats())

qvec = get_embeddings().embed_query(QUERY_PREFIX + "What is the hotel limit in New York?")
for hit in store.search(qvec, k=5):
    print(f"{hit['score']:.3f}  {hit['chunk_id']:16} {hit['title']}")

print("\nOnly Benefits:")
for hit in store.search(qvec, k=3, directory="Benefits"):
    print(f"{hit['score']:.3f}  {hit['chunk_id']:16} {hit['title']}")
```

### ✅ Expected output

```
{'database': 'postgres', 'articles': 50, 'chunks': 535}
0.7xx  KB-TRV-001#...   Business Travel Policy
...
Only Benefits:
0.4xx  KB-BEN-...       ...      ← lower scores: the filter forced it to look in the wrong place
```

### 🛠️ Exercise 7C: write the SQL yourself

In Neon's SQL Editor, find the 5 chunks most similar to the chunk `KB-TOF-001#1`:

```sql
SELECT c.chunk_id, c.title,
       round((1 - (c.embedding <=> ref.embedding))::numeric, 3) AS similarity
FROM kb_chunks c,
     (SELECT embedding FROM kb_chunks WHERE chunk_id = 'KB-TOF-001#1') ref
ORDER BY c.embedding <=> ref.embedding
LIMIT 5;
```

✅ The first row is the chunk itself with similarity `1.000`, followed by other Time Off chunks.

### 🔁 Try changing this

1. Change 7C to only search the `'Payroll'` directory (add a `WHERE`).
2. Open `create_schema()` in `postgres_store.py`. What does the `hnsw` index do? (Hint: it's a "map" for fast approximate search. Glossary: *Vector index*.)
3. **Restore the data** if a lab broke it (this reloads all 50 articles with the default settings):

```python
from scripts.ingest import ingest_all
from app.config import settings
settings.chunk_size, settings.chunk_overlap = 1000, 150
ingest_all(get_store(), reset=True)
```

---

## Lab 8: RAG end to end, by hand

💡 **In plain words:** **RAG** = **R**etrieval-**A**ugmented **G**eneration:
1. **Retrieve** the most relevant chunks (Labs 6 and 7)
2. **Augment** the prompt by pasting those chunks in as "context"
3. **Generate** the answer with the LLM, using only that context

We don't change (fine-tune) the model. We hand it the right pages, like an open-book exam.

🎯 **Why:** it's the core of the whole project.

📍 **Where:** `KnowledgeChatbot.ask()` in `app/rag.py` does all three steps. In this lab you do them **by hand** first, then compare.

### 🛠️ Exercise

```python
from app.db import get_store
from app.rag import get_embeddings, get_llm, QUERY_PREFIX

question = "How many vacation days can I carry over to next year?"

# 1. RETRIEVE
store = get_store()
hits = store.search(get_embeddings().embed_query(QUERY_PREFIX + question), k=4)
hits = [h for h in hits if h["score"] >= 0.40]
print("Retrieved:", [(h["chunk_id"], round(h["score"], 2)) for h in hits])

# 2. AUGMENT
context = "\n\n".join(f"[{h['article_id']}] {h['content']}" for h in hits)
prompt = f"""Answer ONLY from the context. Cite article IDs in [brackets].
If the answer is not in the context, say you don't know.

CONTEXT:
{context}

QUESTION: {question}"""
print(f"\nPrompt is {len(prompt)} characters")

# 3. GENERATE
reply = get_llm().invoke(prompt)
print("\nANSWER:", reply.content)
print(reply.usage_metadata)
```

### ✅ Expected output

```
Retrieved: [('KB-TOF-001#4', 0.7), ...]
Prompt is about 4000 characters
ANSWER: You can carry over up to 5 days (40 hours) of unused vacation. They must be used by March 31 [KB-TOF-001].
```

Now the same with the project's class:

```python
from app.rag import KnowledgeChatbot
bot = KnowledgeChatbot()
result = bot.ask(question, session_id="lab8")
print(result["answer"])
print(result["sources"])

# chat memory: a follow-up that doesn't say "vacation"
result = bot.ask("And what happens to the rest?", session_id="lab8")
print("\nSearched for:", result["standalone_question"])
print(result["answer"])
```

✅ The follow-up gets rewritten into a full question (for example *"What happens to unused vacation days above the carryover limit?"*), and the answer mentions they're forfeited on December 31.

### 🔁 Try changing this

1. **Skip step 1:** send the question to the LLM with **no context**. What does it say? This is why RAG exists.
2. **Break the rules:** remove "Answer ONLY from the context" and ask *"What is Nimbus Peak's stock price?"* with the retrieved chunks. Does it make something up? (Hallucination!)
3. Compare your hand-made prompt with `ANSWER_PROMPT` in `app/rag.py`. What extra rules does the real one have, and why?

---

## Lab 9: LangChain: where and why

💡 **In plain words:** **LangChain** is a toolkit of ready-made building blocks for LLM apps: prompt templates, model connectors, retrievers, output parsers and a way to join them into **chains**. You *could* write everything by hand (you just did in Lab 8!), but LangChain makes the pieces swappable and standard.

🎯 **Why:** it lets us swap Groq ↔ Ollama ↔ Bedrock, or FastEmbed ↔ Ollama embeddings, without touching the RAG logic.

📍 **Where LangChain is used in this project:**

| LangChain piece | What it does | Where |
|---|---|---|
| `ChatGroq` / `ChatOllama` | Talk to the LLM | `get_llm()` in `app/rag.py` |
| `Embeddings` (base class) | A standard shape for embedding models | `app/embeddings.py`, `KnowledgeBaseRetriever` |
| `OllamaEmbeddings` | Embeddings through Ollama (local mode) | `get_embeddings()` |
| `BaseRetriever` | A standard "question in → documents out" component | `KnowledgeBaseRetriever` in `app/rag.py` |
| `Document` | A chunk of text plus metadata | returned by the retriever |
| `ChatPromptTemplate`, `MessagesPlaceholder` | Fill-in-the-blanks prompts with room for chat history | `CONDENSE_PROMPT`, `ANSWER_PROMPT` |
| `StrOutputParser` | Turns the model's message into plain text | the chains |
| **LCEL** (`prompt \| llm \| parser`) | Joins steps into a pipeline | `self.condense_chain`, `self.answer_chain` |
| `HumanMessage`, `AIMessage` | Chat memory entries | `KnowledgeChatbot._remember()` |
| `MarkdownHeaderTextSplitter`, `RecursiveCharacterTextSplitter` | Chunking | `split_article()` in `scripts/ingest.py` |

**Where LangChain is NOT used:** the database code (`app/db/`) is plain SQL, so you can see exactly what HANA and Postgres do. LangGraph is not used yet (Lab 10).

### 🛠️ Exercise: build a mini chain

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.rag import get_llm

prompt = ChatPromptTemplate.from_messages([
    ("system", "You explain HR terms to new employees in exactly {n} short bullet points."),
    ("human", "Explain: {term}"),
])
chain = prompt | get_llm() | StrOutputParser()

print(chain.invoke({"term": "401(k) vesting", "n": 3}))
print(prompt.invoke({"term": "401(k) vesting", "n": 3}).to_messages())   # see what the model receives
```

### ✅ Expected output

Three short bullet points about vesting, then the list of messages: a `SystemMessage` with `{n}` filled in as `3`, and a `HumanMessage` "Explain: 401(k) vesting".

Now use the project's retriever as a LangChain component:

```python
from app.rag import KnowledgeBaseRetriever, get_embeddings
from app.db import get_store

retriever = KnowledgeBaseRetriever(store=get_store(), embeddings=get_embeddings(), k=3, directory="Benefits")
docs = retriever.invoke("How much does the company put in my HSA?")
for d in docs:
    print(d.metadata["article_id"], round(d.metadata["score"], 2), d.page_content[:80])
```

✅ Three `Document`s from KB-BEN-001 (the HSA contribution is in the medical plans article).

### 🔁 Try changing this

1. Add a third step to the mini chain that makes the answer UPPERCASE. (Hint: `from langchain_core.runnables import RunnableLambda`, then `| RunnableLambda(str.upper)`.)
2. Use `chain.stream({...})` in a `for` loop and print each piece with `end=""`. That's how the chat widget shows words one by one.
3. Find `self.answer_chain = ...` in `app/rag.py`. Draw the pipeline on paper: what goes in, what comes out of each step?

---

## Lab 10: LangGraph (optional)

💡 **In plain words:** **LangGraph** builds AI workflows as a **graph**: **nodes** are steps (Python functions), **edges** are arrows between them, and a shared **state** (a dictionary) flows through. **Conditional edges** let the workflow decide where to go next. This is how **agents** are built: the AI chooses its own path, can loop back and retry, or call tools.

🎯 **Why:** today our chatbot always does the same steps. A graph lets it **route**: answer "hello" without searching, search again with a better query if nothing was found, or (in the future) call a SuccessFactors API for *your* leave balance. It's on the roadmap as **agentic RAG**.

📍 **Where:** not in the project yet. You'll build the first graph here.

### 🛠️ Exercise: a router with two paths

```
START → classify ──"smalltalk"──► smalltalk → END
                 └─"knowledge"──► knowledge (RAG) → END
```

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from app.rag import KnowledgeChatbot

bot = KnowledgeChatbot()

class State(TypedDict):
    question: str
    route: str
    answer: str

def classify(state: State) -> dict:
    q = state["question"].lower().strip(" !?.")
    greetings = {"hi", "hello", "hey", "thanks", "thank you"}
    return {"route": "smalltalk" if q in greetings else "knowledge"}

def smalltalk(state: State) -> dict:
    return {"answer": "Hi! Ask me about HR, payroll, benefits, IT or travel policies."}

def knowledge(state: State) -> dict:
    return {"answer": bot.ask(state["question"], session_id="lab10")["answer"]}

graph = StateGraph(State)
graph.add_node("classify", classify)
graph.add_node("smalltalk", smalltalk)
graph.add_node("knowledge", knowledge)
graph.add_edge(START, "classify")
graph.add_conditional_edges("classify", lambda s: s["route"],
                            {"smalltalk": "smalltalk", "knowledge": "knowledge"})
graph.add_edge("smalltalk", END)
graph.add_edge("knowledge", END)
app = graph.compile()

for q in ["hello!", "What is the 401k company match?"]:
    out = app.invoke({"question": q})
    print(f"[{out['route']}] {q}\n  → {out['answer'][:150]}\n")

print(app.get_graph().draw_mermaid())
```

### ✅ Expected output

```
[smalltalk] hello!
  → Hi! Ask me about HR, payroll, benefits, IT or travel policies.

[knowledge] What is the 401k company match?
  → Nimbus Peak matches 100% of the first 4% you contribute, plus 50% of the next 2% ... [KB-BEN-003]
```

followed by Mermaid diagram text. Paste it into https://mermaid.live to see your graph drawn.

### 🔁 Try changing this

1. **Let the LLM classify:** replace the `greetings` rule with an LLM call: *"Reply with one word, smalltalk or knowledge: {question}"*. Test it with "good morning" and "thx a lot".
2. **Add a retry loop:** add a node `rewrite` that asks the LLM to rephrase the question. If `knowledge` returns the "couldn't find" message, route to `rewrite`, then back to `knowledge` (max one retry, store a counter in the state).
3. **Add a third route** `"escalate"` for questions containing "complaint" or "harassment" that answers with how to contact Employee Relations (KB-HRP-002).

---

## Lab 11: Parameters

💡 **In plain words:** **parameters** (here: settings, or "knobs") change how the system behaves without changing code. In this project they live in one place and can be set from the Space settings or a `.env` file.

🎯 **Why:** tuning these is most of the real work of making a RAG system good.

📍 **Where:** `app/config.py` (`Settings` class). Each one is used here:

| Parameter | Default | What it changes | Used in |
|---|---|---|---|
| `LLM_TEMPERATURE` | 0.1 | Randomness. 0 = focused and repeatable; 1 = creative and varied | `get_llm()` |
| `max_tokens` | 800 | Longest answer allowed | `get_llm()` |
| `TOP_K` | 4 | How many chunks are retrieved | `KnowledgeChatbot._retrieve()` |
| `MIN_SCORE` | 0.40 | Chunks below this similarity are ignored | `KnowledgeBaseRetriever` |
| `CHUNK_SIZE` | 1000 | Max characters per chunk | `split_article()` |
| `CHUNK_OVERLAP` | 150 | Characters shared between neighbouring chunks | `split_article()` |
| `MEMORY_TURNS` | 6 | How many past Q&A pairs are remembered | `KnowledgeChatbot._recent()` |
| `GROQ_MODEL` | llama-3.1-8b-instant | Which model writes answers | `get_llm()` |

### 🛠️ Exercise: temperature

```python
from app.config import settings
from app.rag import get_llm

for t in [0.0, 1.0]:
    settings.llm_temperature = t
    llm = get_llm()
    print(f"\n=== temperature {t} ===")
    for _ in range(3):
        print("-", llm.invoke("Give a 6-word slogan for an HR help desk.").content)
settings.llm_temperature = 0.1
```

### ✅ Expected output

At `0.0` the three slogans are (almost) identical. At `1.0` they're all different. For HR policy answers we want low temperature: correct and consistent beats creative.

### 🛠️ Exercise: top_k and min_score

```python
from app.rag import KnowledgeChatbot
from app.config import settings

q = "What should I do if my laptop is stolen?"
for k, ms in [(1, 0.40), (4, 0.40), (4, 0.80)]:
    settings.top_k, settings.min_score = k, ms
    r = KnowledgeChatbot().ask(q, session_id=f"p{k}{ms}")
    print(f"\nTOP_K={k} MIN_SCORE={ms} sources={[s['article_id'] for s in r['sources']]}")
    print(r["answer"][:250])
settings.top_k, settings.min_score = 4, 0.40
```

✅ `TOP_K=1` gives a shorter answer from one chunk; `TOP_K=4` a fuller one; `MIN_SCORE=0.80` probably finds nothing and answers "I couldn't find that".

### 🔁 Try changing this

1. Set `max_tokens=30` in a copy of `get_llm()` (or call `ChatGroq(..., max_tokens=30)` yourself). What happens to the answer?
2. Set `settings.groq_model = "llama-3.3-70b-versatile"` and ask a tricky question (*"If I have worked here 6 years and 11 months, how many vacation days do I get, and what changes next month?"*). Compare with the 8B model.
3. Change `TOP_K` in your **live Space** (Settings → Variables). It restarts with the new value. No code change, no redeploy.

---

## Lab 12: Ollama vs Groq vs AWS Bedrock

💡 **In plain words:** the **same open model** (Llama 3.1) can run in different places. A *provider* is who runs it:

| Provider | Where the model runs | Cost | Good for |
|---|---|---|---|
| **Ollama** | Your own computer | Free | Offline work, maximum privacy, no limits |
| **Groq** | Groq's cloud (very fast LPU chips) | Free tier | Demos and prototypes, no hardware needed |
| **AWS Bedrock** | Amazon's cloud, inside your AWS account | Pay per token (small) | Enterprise: security, SLAs, data stays in your AWS account |
| *SAP Generative AI Hub* | SAP AI Core on BTP | SAP licence | SAP landscapes |

🎯 **Why:** you choose based on privacy, cost, speed and company policy, and with LangChain the swap is a few lines.

📍 **Where:** `get_llm()` in `app/rag.py`. Each provider is one `if` branch that returns a LangChain chat model. Everything else (prompts, chains, retriever) stays the same.

### 🛠️ Exercise 12A: Groq (you've been using it)

```python
from langchain_groq import ChatGroq
import os
llm = ChatGroq(model="llama-3.1-8b-instant", api_key=os.environ["GROQ_API_KEY"], temperature=0.1)
print(llm.invoke("Say hello in 5 words.").content)
```

### 🛠️ Exercise 12B: Ollama (on a laptop, optional)

On a computer with Ollama installed (see `docs/LOCAL_SETUP.md`), after `ollama pull llama3.1:8b`:

```python
from langchain_ollama import ChatOllama
llm = ChatOllama(model="llama3.1:8b", temperature=0.1)
print(llm.invoke("Say hello in 5 words.").content)
```

To switch the **whole app** to Ollama: set `LLM_PROVIDER=ollama`. Because Ollama runs on your machine, it can't be used from Hugging Face Spaces.

### 🛠️ Exercise 12C: AWS Bedrock (read-through, or try with an AWS account)

Bedrock isn't free: it needs an AWS account, and each request costs a fraction of a cent. You also need to enable access to the Llama model in the Bedrock console first. The code looks like this:

```python
# pip install langchain-aws
from langchain_aws import ChatBedrockConverse

llm = ChatBedrockConverse(
    model="meta.llama3-1-8b-instruct-v1:0",   # check the exact model ID in your Bedrock console
    region_name="us-east-1",
    temperature=0.1,
)   # credentials come from AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY
print(llm.invoke("Say hello in 5 words.").content)
```

### 🔁 Try changing this

1. **Add Bedrock to the app** (in your Colab copy first): add an `elif provider == "bedrock":` branch to `get_llm()` that returns the `ChatBedrockConverse` above, and add `bedrock` to the error message. That's the entire change. Why doesn't anything else need to change?
2. Time 3 requests on Groq with `import time; t=time.time(); ...; print(time.time()-t)`. Compare with Ollama on a laptop if you have one.
3. Write down for your demo: which provider would you recommend for (a) a demo, (b) an HR system with confidential employee data, (c) a company already on AWS? Why?

---

## Lab 13: Docker

💡 **In plain words:** **Docker** packages an app *with everything it needs* (the right Python version, libraries, files and start command) into an **image**. Running an image creates a **container**: a sealed box that works the same on any computer. The recipe for an image is a **Dockerfile**.

🎯 **Why:** Hugging Face Spaces doesn't know our app. It reads our `Dockerfile`, builds the image, and runs it. The same image would run on AWS, SAP BTP Kyma, or a laptop.

📍 **Where:** `Dockerfile` (how to build the app), `.dockerignore` (files to leave out), and `docker-compose.yml` (local-only: starts a Postgres database container).

### 🛠️ Exercise 13A: read the Dockerfile

Open `Dockerfile` on GitHub and match each line to its purpose:

| Line | Purpose |
|---|---|
| `FROM python:3.12-slim` | Start from a small Linux image with Python 3.12 |
| `RUN useradd -m -u 1000 user` / `USER user` | Don't run as administrator (Hugging Face requires user 1000) |
| `WORKDIR /home/user/app` | The folder where our code lives inside the container |
| `COPY requirements.txt .` then `RUN pip install ...` | Install libraries. Copied first so Docker can reuse this slow step when only code changes (*layer caching*) |
| `RUN python -c "...TextEmbedding(...)"` | Download the embedding model at **build** time, so the app starts fast |
| `COPY . .` | Copy the rest of the code |
| `EXPOSE 7860` | The port the app listens on (Hugging Face expects 7860) |
| `CMD ["uvicorn", ...]` | The command that runs when the container starts |

### 🛠️ Exercise 13B: watch it build

In your Hugging Face Space → **Logs** → **Build**. Find each Dockerfile step in the log (`Step 1/…`, `RUN pip install ...`, the model download). Then click ⋮ → **Restart Space** and notice it starts faster than the first build. Why?

### 🛠️ Exercise 13C: run Docker yourself, in the browser (optional)

1. Go to https://labs.play-with-docker.com and sign in with a free Docker Hub account → **Start** → **+ ADD NEW INSTANCE**.
2. In the terminal that appears, type:

```bash
docker run --rm hello-world
docker run -d --name db -e POSTGRES_PASSWORD=lab -p 5432:5432 pgvector/pgvector:pg16
docker ps
docker exec -it db psql -U postgres -c "CREATE EXTENSION vector; SELECT '[1,2,3]'::vector <=> '[1,2,4]'::vector AS distance;"
```

### ✅ Expected output

`Hello from Docker!`, then a running `db` container in `docker ps`, then a small distance like `0.0074`: you just ran pgvector in a container.

### 🔁 Try changing this

1. In Play with Docker, clone the repo (`git clone https://github.com/dharanig977/sf-knowledge-chatbot.git && cd sf-knowledge-chatbot`) and build the image: `docker build -t sfbot .` How long does each step take?
2. Run it with your secrets: `docker run -p 7860:7860 -e GROQ_API_KEY=... -e DATABASE_URL=... sfbot`, then click the **7860** link that appears. It's the same app as your Space.
3. What would break if we moved `COPY . .` **above** the `pip install` line? (Think about caching when you edit one article.)

---

## 🏆 Capstone

Put everything together by improving the real app. Pick one or more:

1. **Better cleansing** (Labs 3, 4, 7): add your `clean_text()` to `scripts/ingest.py`, reload the data, and compare 5 answers before and after.
2. **Smarter chatbot** (Lab 10): add your LangGraph router to `app/rag.py` so greetings skip the database search. Push it and test in the live portal.
3. **New provider** (Lab 12): add Bedrock (or another provider) as a third `LLM_PROVIDER` option.
4. **New endpoint** (Lab 2): add `GET /api/search?q=...` that returns the top 5 chunks with scores but no LLM answer. Great for debugging retrieval.
5. **Evaluation**: write 10 questions with the article ID that *should* be retrieved. Write a loop that checks whether that ID is in `result["sources"]` and prints a score like `8/10`. Then use it to pick the best `CHUNK_SIZE` and `TOP_K`. This is how real teams tune RAG.

For each change: edit on GitHub (or in Colab, then copy to GitHub), commit, and watch the GitHub Action redeploy your Space.

🎉 When you can explain every row in [the Lab 9 table](#lab-9-langchain-where-and-why) and the [Lab 11 table](#lab-11-parameters) without looking, you understand this project end to end.
