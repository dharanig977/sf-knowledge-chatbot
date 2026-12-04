"""
Offline tests: no database, no Ollama needed.
Run:  pip install pytest   then   pytest -q
"""
from langchain_core.documents import Document

from app.knowledge import DIRECTORIES, load_articles
from app.rag import format_context, unique_sources
from scripts.ingest import split_article


def test_fifty_articles_ten_directories():
    articles = load_articles()
    assert len(articles) == 50
    counts = {d["name"]: 0 for d in DIRECTORIES}
    for a in articles:
        counts[a["directory"]] += 1
    assert all(n == 5 for n in counts.values())


def test_article_length_and_unique_ids():
    articles = load_articles()
    assert len({a["id"] for a in articles}) == 50
    for a in articles:
        assert 600 <= a["word_count"] <= 1200, a["id"]


def test_chunks_are_small_and_titled():
    a = load_articles()[0]
    chunks = split_article(a)
    assert len(chunks) > 1
    assert all(c.startswith(a["title"]) for c in chunks)
    assert all(len(c) <= 1000 + len(a["title"]) + 40 for c in chunks)


def test_context_labels_and_sources():
    docs = [
        Document(page_content="Payday is the 15th.", metadata={"chunk_id": "KB-PAY-001#0", "article_id": "KB-PAY-001",
                 "title": "Pay Schedule", "directory": "Payroll", "score": 0.7}),
        Document(page_content="More.", metadata={"chunk_id": "KB-PAY-001#1", "article_id": "KB-PAY-001",
                 "title": "Pay Schedule", "directory": "Payroll", "score": 0.6}),
    ]
    assert "[KB-PAY-001]" in format_context(docs)
    assert unique_sources(docs) == [{"article_id": "KB-PAY-001", "title": "Pay Schedule",
                                     "directory": "Payroll", "score": 0.7}]
