# 🎤 Demo Script (10 minutes)

A rehearsed plan for presenting the SF Knowledge Chatbot. Practice it at least twice the day before.

---

## ⏰ 30 minutes before the demo

- [ ] Plug in your laptop (LLMs drain batteries) and close heavy apps (Teams video, many browser tabs).
- [ ] Start **Ollama** and **Docker Desktop** (or start your **HANA Cloud instance**: trial instances stop every night!).
- [ ] Open a terminal in the project folder and activate the venv:
      🪟 `.venv\Scripts\Activate.ps1`   🍎 `source .venv/bin/activate`
- [ ] `docker compose up -d` (if using Postgres)
- [ ] `python -m scripts.check_setup` → all ✅
- [ ] `uvicorn app.main:app` (no `--reload` during the demo)
- [ ] **Warm up the model** so the first answer isn't slow:
      `python -m scripts.ask -q "When is payday?"`
- [ ] Open http://localhost:8000 and http://localhost:8000/docs in two browser tabs. Zoom the browser to 125% so the audience can read.
- [ ] Open `app/rag.py` (scrolled to `ANSWER_PROMPT`) and `app/db/hana_store.py` in VS Code, in case someone asks to see code.

---

## 🎬 The demo flow

### 1. The problem (1 minute)

> "Employees spend a lot of time searching portals for HR and policy answers, or they raise tickets for questions that are already documented. General AI chatbots can't help, because they've never seen our internal policies, and they confidently make things up."

**Show it:** in a terminal, run
```bash
ollama run llama3.1:8b "How many vacation days do Nimbus Peak employees get?"
```
> "This is the raw model. It doesn't know, so it guesses."

### 2. The portal (1 minute)

Open **http://localhost:8000**.

> "This is a mock SuccessFactors-style learning portal for a fictional company. It has 50 knowledge base articles in 10 directories: HR Policies, Payroll, Benefits and so on."

Click **Payroll → Understanding Your Payslip** to show a real article. Point at the article ID badge.

### 3. Ask the assistant (3 minutes)

Click **💬 Ask Hub Assistant**.

| # | Type this | What to point out | Expected source |
|---|---|---|---|
| 1 | `How many vacation days do I get?` | Same question as the raw model, now correct: 15 / 20 / 25 days by years of service. **Click the citation** to open the article | KB-TOF-001 |
| 2 | `And how many can I carry over?` | **Chat memory**: the question doesn't mention vacation. Point at "🔎 Searched for: ..." which shows the rewritten question. Answer: 5 days, used by March 31 | KB-TOF-001 |
| 3 | Set **Search in → Travel and Expenses**, then `What's the hotel limit in New York?` | **Directory filter**: sources only from Travel. Answer: 350 dollars a night (high-cost city) | KB-TRV-001 |
| 4 | Set back to **All directories**, then `I clicked a link in a phishing email. What should I do?` | A practical, step-by-step answer from IT and Security | KB-ITS-002 |
| 5 | `What is the 401k company match?` | Numbers come straight from the policy: 100% of first 4% + 50% of next 2% = 5% max | KB-BEN-003 |
| 6 | `What is Nimbus Peak's stock price?` | **Guardrail**: it says it couldn't find it instead of inventing an answer | none |

Backup questions if you have time: `Can I accept concert tickets from a supplier?` (KB-CMP-002), `When is the open enrollment period?` (KB-BEN-002), `How long is parental leave?` (KB-TOF-003).

### 4. How it works (3 minutes)

Show the flow diagram (`docs/flow.svg`, or the architecture in README.md).

> "This is called **RAG: Retrieval-Augmented Generation**. We don't retrain the model. When a question comes in:
> 1. **Retrieve**: we turn the question into a vector of 768 numbers with an embedding model, and SAP HANA Cloud's vector engine finds the 4 most similar article chunks using cosine similarity.
> 2. **Augment**: we put those chunks into the prompt, with strict rules: answer only from this context, and cite the article.
> 3. **Generate**: Llama 3.1, an open-source model running locally through Ollama, writes the answer."

Key points to say:
- **Private**: the model runs on this laptop; no company data goes to an external AI service.
- **Always current**: update an article, re-run ingest, and the bot knows within a minute. No retraining.
- **Trustworthy**: every answer has clickable sources.
- **SAP-native storage**: articles in an `NCLOB` column, vectors in a `REAL_VECTOR(768)` column, searched with `COSINE_SIMILARITY`. Postgres + pgvector is a drop-in fallback, switched with one line in `.env`.
- **LangChain** glues it together: retriever, prompt templates, chains and chat memory.

Optional: show `ANSWER_PROMPT` in `app/rag.py`, or the `search()` SQL in `app/db/hana_store.py`.

### 5. Roadmap and close (1 minute)

> "Next steps: **hybrid search** (vectors plus keywords), **re-ranking** for higher accuracy, an **agentic version with LangGraph** that can call SuccessFactors APIs (like checking *your* leave balance), and **fine-tuning** for company tone, used together with RAG, not instead of it."

> "The code is on GitHub as `sf-knowledge-chatbot`. Questions?"

---

## 🆘 If something goes wrong

| Problem during demo | What to do |
|---|---|
| Answer is slow | Say: "It's running entirely on this laptop's CPU. On a server GPU this takes about a second." Keep talking about the architecture while it streams |
| HANA connection fails | Stop uvicorn, set `VECTOR_DB=postgres` in `.env`, start uvicorn again. (Ingest into Postgres the day before so it's ready!) Say: "This is exactly why the database is switchable" |
| Ollama crashed | Restart the Ollama app, then repeat the question |
| Portal won't load | Use the terminal: `python -m scripts.ask` works without the web UI |
| Model gives a weird answer | Click the source citation and show the article: "This is why we always show sources" |

## ❓ Likely audience questions

- **"Why not just use ChatGPT?"** Data privacy (policies and employee data stay in-house), no per-question cost, and we control the model.
- **"Why not fine-tune?"** Fine-tuning is expensive, must be redone for every policy change, and still hallucinates. RAG gives current facts with citations. Fine-tuning is on the roadmap for tone, combined with RAG.
- **"How accurate is it?"** It's as good as the articles and the retrieval. Next step is an evaluation set of real questions with expected answers, measured automatically (RAGAS).
- **"Can it handle permissions?"** Not yet in the demo. In production, each chunk would carry access metadata and the search would filter by the user's role, the same way the directory filter works today.
- **"Does it scale?"** HANA Cloud's vector engine handles millions of vectors, and Ollama can be replaced by a GPU server or SAP Generative AI Hub without changing the RAG code.
