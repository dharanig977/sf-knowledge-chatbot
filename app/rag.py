"""
rag.py - the heart of the chatbot: Retrieval-Augmented Generation (RAG).

RAG in plain words:
  1. RETRIEVE: turn the question into a vector, ask the database for the
               most similar article chunks.
  2. AUGMENT:  paste those chunks into the prompt as "context".
  3. GENERATE: Llama 3.1 writes an answer using ONLY that context,
               and cites which articles it used.

We never change (fine-tune) the model. We just give it the right pages to
read at question time - like an open-book exam.

LangChain pieces used here:
  * OllamaEmbeddings   - calls nomic-embed-text to make vectors
  * ChatOllama         - calls Llama 3.1 8B to write text
  * BaseRetriever      - our own retriever that searches HANA or Postgres
  * ChatPromptTemplate - fill-in-the-blanks prompts
  * HumanMessage / AIMessage - the chat memory (a list of past messages per user session)
  * The "|" pipe (LCEL) - chains prompt -> model -> text parser together
"""
from __future__ import annotations

from typing import Iterator, Optional

from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.retrievers import BaseRetriever
from langchain_ollama import ChatOllama, OllamaEmbeddings

from app.config import settings
from app.db import get_store
from app.db.base import VectorStore

# nomic-embed-text was trained with these task prefixes; using them improves search.
DOC_PREFIX = "search_document: "
QUERY_PREFIX = "search_query: "


def get_embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(model=settings.embedding_model, base_url=settings.ollama_base_url)


def get_llm() -> ChatOllama:
    return ChatOllama(
        model=settings.llm_model,
        base_url=settings.ollama_base_url,
        temperature=settings.llm_temperature,
        num_ctx=8192,  # how many tokens (word pieces) the model can "see" at once
    )


# --------------------------------------------------------------------------- #
# 1. RETRIEVE - a LangChain retriever that searches our own database tables   #
# --------------------------------------------------------------------------- #
class KnowledgeBaseRetriever(BaseRetriever):
    """Searches KB_CHUNKS in HANA or Postgres. Optionally only one directory."""

    store: VectorStore
    embeddings: Embeddings   # any LangChain embeddings model (we use OllamaEmbeddings)
    k: int = 4
    min_score: float = 0.40
    directory: Optional[str] = None

    model_config = {"arbitrary_types_allowed": True}

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        qvec = self.embeddings.embed_query(QUERY_PREFIX + query)
        hits = self.store.search(qvec, k=self.k, directory=self.directory)
        return [
            Document(
                page_content=h["content"],
                metadata={k: h[k] for k in ("chunk_id", "article_id", "title", "directory", "score")},
            )
            for h in hits
            if h["score"] >= self.min_score
        ]


# --------------------------------------------------------------------------- #
# 2. PROMPTS                                                                  #
# --------------------------------------------------------------------------- #
# Turns a follow-up like "what about for part-timers?" into a full question,
# using the chat history. Without this, search would not know what "that" means.
CONDENSE_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "Rewrite the user's latest message as ONE standalone question that can be "
     "understood without the conversation. Keep it short. Do not answer it. "
     "Output only the rewritten question."),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

ANSWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are the SF Learning Hub Assistant for Nimbus Peak Industries, helping employees "
     "with HR, payroll, benefits, IT and policy questions.\n"
     "RULES:\n"
     "1. Answer ONLY using the CONTEXT below. Do not use outside knowledge.\n"
     "2. If the context does not contain the answer, say: \"I couldn't find that in the "
     "knowledge base. Please contact the People Services Desk.\" Do not guess.\n"
     "3. After each fact, cite the article ID in square brackets, e.g. [KB-PAY-002].\n"
     "4. Be concise and friendly. Use short bullet points for steps or lists.\n\n"
     "CONTEXT:\n{context}"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

NOT_FOUND = ("I couldn't find that in the knowledge base. Please contact the "
             "People Services Desk (ext. 4500 or peopleservices@nimbuspeak.example).")


def format_context(docs: list[Document]) -> str:
    """Label every chunk with its article ID so the LLM can cite it."""
    return "\n\n".join(
        f"[{d.metadata['article_id']}] {d.metadata['title']} ({d.metadata['directory']})\n"
        f"{d.page_content}"
        for d in docs
    )


def unique_sources(docs: list[Document]) -> list[dict]:
    """One entry per article (best score), for the 'Sources' list in the UI."""
    best: dict[str, dict] = {}
    for d in docs:
        m = d.metadata
        if m["article_id"] not in best or m["score"] > best[m["article_id"]]["score"]:
            best[m["article_id"]] = {
                "article_id": m["article_id"], "title": m["title"],
                "directory": m["directory"], "score": round(m["score"], 3),
            }
    return sorted(best.values(), key=lambda s: s["score"], reverse=True)


# --------------------------------------------------------------------------- #
# 3. THE CHATBOT (retrieve + augment + generate + memory)                     #
# --------------------------------------------------------------------------- #
class KnowledgeChatbot:
    def __init__(self, store: VectorStore | None = None):
        self.store = store or get_store()
        self.embeddings = get_embeddings()
        self.llm = get_llm()
        # chat memory: session_id -> list of past messages (kept in RAM, lost on restart)
        self.sessions: dict[str, list[BaseMessage]] = {}
        # LCEL chains: prompt | model | parser
        self.condense_chain = CONDENSE_PROMPT | self.llm | StrOutputParser()
        self.answer_chain = ANSWER_PROMPT | self.llm | StrOutputParser()

    # ---- chat memory ----
    def history(self, session_id: str) -> list[BaseMessage]:
        return self.sessions.setdefault(session_id, [])

    def reset(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)

    def _recent(self, session_id: str):
        # keep only the last N question/answer pairs so the prompt stays small
        return self.history(session_id)[-2 * settings.memory_turns:]

    # ---- steps ----
    def _standalone(self, question: str, past) -> str:
        if not past:
            return question
        return self.condense_chain.invoke({"history": past, "question": question}).strip() or question

    def _retrieve(self, query: str, directory: Optional[str]) -> list[Document]:
        retriever = KnowledgeBaseRetriever(
            store=self.store, embeddings=self.embeddings,
            k=settings.top_k, min_score=settings.min_score, directory=directory or None,
        )
        return retriever.invoke(query)

    def prepare(self, question: str, session_id: str, directory: Optional[str]):
        past = self._recent(session_id)
        standalone = self._standalone(question, past)
        docs = self._retrieve(standalone, directory)
        return past, standalone, docs

    def ask(self, question: str, session_id: str = "default", directory: Optional[str] = None) -> dict:
        """Non-streaming: returns the whole answer at once (used by scripts/ask.py)."""
        past, standalone, docs = self.prepare(question, session_id, directory)
        if not docs:
            answer = NOT_FOUND
        else:
            answer = self.answer_chain.invoke(
                {"context": format_context(docs), "history": past, "question": question}
            )
        self._remember(session_id, question, answer)
        return {"answer": answer, "sources": unique_sources(docs), "standalone_question": standalone}

    def stream(self, question: str, session_id: str = "default",
               directory: Optional[str] = None) -> Iterator[dict]:
        """Streaming: yields events so the UI can show words as they are written."""
        past, standalone, docs = self.prepare(question, session_id, directory)
        yield {"type": "sources", "sources": unique_sources(docs), "standalone_question": standalone}
        parts: list[str] = []
        if not docs:
            parts.append(NOT_FOUND)
            yield {"type": "token", "text": NOT_FOUND}
        else:
            for piece in self.answer_chain.stream(
                {"context": format_context(docs), "history": past, "question": question}
            ):
                parts.append(piece)
                yield {"type": "token", "text": piece}
        self._remember(session_id, question, "".join(parts))
        yield {"type": "done"}

    def _remember(self, session_id: str, question: str, answer: str) -> None:
        self.history(session_id).extend([HumanMessage(question), AIMessage(answer)])
