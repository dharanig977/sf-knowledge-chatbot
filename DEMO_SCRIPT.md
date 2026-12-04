# 🎤 Demo Script (10 minutes)

A rehearsed plan for presenting the SF Knowledge Chatbot. Practice it at least twice the day before.

---

## ⏰ 30 minutes before the demo

- [ ] Open your Space URL (`https://<your-hf-username>-sf-knowledge-chatbot.hf.space`). If it says **Sleeping**, it wakes in 1 to 2 minutes. Free Spaces sleep after about 48 hours without visitors.
- [ ] Open `/api/health` on the same URL and check it shows `"articles": 50` and `"chunks": 535`.
- [ ] **Warm up**: ask one question in the chat (*"When is payday?"*). This also wakes the Neon database.
- [ ] If you'll show HANA: start your **HANA Cloud instance** in HANA Cloud Central (trial instances stop every night).
- [ ] Open three browser tabs: the portal, `/docs`, and the **Groq Playground** (https://console.groq.com/playground) with `llama-3.1-8b-instant` selected. Zoom the browser to 125% so the audience can read.
- [ ] Optional tabs: the GitHub repo (to show code), the Neon **SQL Editor** (to show the tables).
- [ ] Have a mobile hotspot ready in case the venue Wi-Fi fails. Everything is online.

---

## 🎬 The demo flow

### 1. The problem (1 minute)

> "Employees spend a lot of time searching portals for HR and policy answers, or they raise tickets for questions that are already documented. General AI chatbots can't help, because they've never seen our internal policies, and they confidently make things up."

**Show it:** in the Groq Playground tab, ask `llama-3.1-8b-instant`:
`How many vacation days do Nimbus Peak employees get?`
> "This is the raw model. It doesn't know, so it guesses."

### 2. The portal (1 minute)

Open the **portal tab** (your Space URL).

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
> 1. **Retrieve**: we turn the question into a vector of 768 numbers with an embedding model, and the vector database (Postgres with pgvector on Neon today, or SAP HANA Cloud's vector engine) finds the 4 most similar article chunks using cosine similarity.
> 2. **Augment**: we put those chunks into the prompt, with strict rules: answer only from this context, and cite the article.
> 3. **Generate**: Llama 3.1, an open-source model served by Groq, writes the answer."

Key points to say:
- **Open-source and portable**: it's the open Llama 3.1 model. Today Groq runs it for free; the same code runs it fully offline with Ollama, or on Amazon Bedrock or SAP Generative AI Hub in production.
- **Free to run**: Groq, Neon and Hugging Face free tiers; no credit card.
- **Always current**: update an article, re-run ingest, and the bot knows within a minute. No retraining.
- **Trustworthy**: every answer has clickable sources.
- **SAP-native option**: on SAP HANA Cloud, articles sit in an `NCLOB` column and vectors in a `REAL_VECTOR(768)` column, searched with `COSINE_SIMILARITY`. Switching between Neon and HANA is one setting (`VECTOR_DB`).
- **LangChain** glues it together: retriever, prompt templates, chains and chat memory.

Optional: show `ANSWER_PROMPT` in `app/rag.py` on GitHub, the `search()` SQL in `app/db/hana_store.py`, or run the similarity query from TUTORIAL Part 8 in Neon's SQL Editor.

### 5. Roadmap and close (1 minute)

> "Next steps: **hybrid search** (vectors plus keywords), **re-ranking** for higher accuracy, an **agentic version with LangGraph** that can call SuccessFactors APIs (like checking *your* leave balance), **fine-tuning** for company tone (used together with RAG, not instead of it), and moving the LLM to an enterprise service like **Amazon Bedrock** or **SAP Generative AI Hub**."

> "The code is on GitHub as `sf-knowledge-chatbot`. Questions?"

---

## 🆘 If something goes wrong

| Problem during demo | What to do |
|---|---|
| Space is sleeping or restarting | Keep talking through the architecture slide; it wakes in 1 to 2 minutes |
| Answer says rate limit (429) | Groq's free tier allows about 30 questions per minute. Wait a few seconds and ask again |
| HANA connection fails | In the Space settings set `VECTOR_DB=postgres` (Neon is always on). Say: "This is exactly why the database is switchable" |
| Internet fails | Switch to your phone's hotspot |
| Model gives a weird answer | Click the source citation and show the article: "This is why we always show sources" |

## ❓ Likely audience questions

- **"Why not just use ChatGPT?"** It's an open-source model we can run anywhere, including fully inside our own network (Ollama) for data privacy. There's no lock-in and no per-question cost on the free tier, and answers are grounded in our own articles with citations.
- **"Why not fine-tune?"** Fine-tuning is expensive, must be redone for every policy change, and still hallucinates. RAG gives current facts with citations. Fine-tuning is on the roadmap for tone, combined with RAG.
- **"How accurate is it?"** It's as good as the articles and the retrieval. Next step is an evaluation set of real questions with expected answers, measured automatically (RAGAS).
- **"Can it handle permissions?"** Not yet in the demo. In production, each chunk would carry access metadata and the search would filter by the user's role, the same way the directory filter works today.
- **"Does it scale?"** HANA Cloud's vector engine and Postgres + pgvector handle millions of vectors, and Groq can be replaced by Amazon Bedrock, a GPU server or SAP Generative AI Hub without changing the RAG code.
- **"Is company data sent to Groq?"** The question and the retrieved article chunks are, to generate the answer. For confidential data, run the same code with Ollama on internal servers, or use an enterprise service with a data processing agreement.
