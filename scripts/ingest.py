"""
ingest.py - loads the 50 articles into the vector database.

Run:   python -m scripts.ingest            (re-creates the tables, then loads)

Steps for every article:
  1. READ     the Markdown file (front matter = metadata, rest = body)
  2. SAVE     the full article into KB_ARTICLES (body goes in NCLOB/TEXT)
  3. SPLIT    the body into ~1000 character chunks (with 150 char overlap)
  4. EMBED    each chunk with nomic-embed-text -> 768 numbers
  5. SAVE     chunks + vectors into KB_CHUNKS (REAL_VECTOR / vector column)
"""
import argparse
import time

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from app.config import settings
from app.db import get_store
from app.knowledge import load_articles
from app.rag import DOC_PREFIX, get_embeddings


def split_article(article: dict) -> list[str]:
    """Split by Markdown headings first (keeps sections together), then by size."""
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")], strip_headers=False
    )
    size_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap
    )
    sections = header_splitter.split_text(article["body"])
    chunks = size_splitter.split_documents(sections)
    # Put the title on every chunk so each chunk "knows" which article it came from.
    return [f"{article['title']} ({article['directory']})\n{c.page_content}" for c in chunks]


def ingest_all(store, reset: bool = True, log=print) -> dict:
    """Load every article into `store`. Used by this script AND by the web app on
    start-up (AUTO_INGEST), so the online version fills an empty database by itself."""
    started = time.time()
    articles = load_articles()
    log(f"📚 Found {len(articles)} articles in {settings.kb_dir}")
    log(f"🗄️  Using database: {store.name}")
    store.create_schema(reset=reset)

    embeddings = get_embeddings()
    for i, a in enumerate(articles, start=1):
        pieces = split_article(a)
        vectors = embeddings.embed_documents([DOC_PREFIX + p for p in pieces])
        store.upsert_article(a)
        store.insert_chunks([
            {"chunk_id": f"{a['id']}#{n}", "article_id": a["id"], "chunk_index": n,
             "directory": a["directory"], "title": a["title"], "content": text, "embedding": vec}
            for n, (text, vec) in enumerate(zip(pieces, vectors))
        ])
        log(f"  [{i:2}/{len(articles)}] {a['id']:<11} {len(pieces)} chunks  {a['title']}")

    stats = store.stats()
    log(f"\n✅ Done: {stats}  in {time.time() - started:.0f}s")
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Load knowledge base articles into the vector DB")
    parser.add_argument("--keep", action="store_true", help="don't drop existing tables first")
    args = parser.parse_args()
    store = get_store()
    ingest_all(store, reset=not args.keep)
    store.close()


if __name__ == "__main__":
    main()
