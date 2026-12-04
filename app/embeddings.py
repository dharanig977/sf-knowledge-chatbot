"""
embeddings.py - a tiny LangChain wrapper around FastEmbed.

WHAT:  FastEmbed (by Qdrant) runs small embedding models on the CPU, inside our
       own Python process. We use nomic-embed-text v1.5 (quantized, ~130 MB):
       the same model family as Ollama's nomic-embed-text, 768 numbers per text.
WHY:   Embeddings without any API key, account or extra server. Free forever,
       works on Hugging Face Spaces, and your text never leaves the app.
WHERE: app/rag.py -> get_embeddings() when EMBEDDING_PROVIDER=fastembed.

LangChain only needs two methods from an embeddings class:
  embed_documents(list_of_texts) and embed_query(text).
"""
from langchain_core.embeddings import Embeddings


class FastEmbedEmbeddings(Embeddings):
    def __init__(self, model_name: str):
        from fastembed import TextEmbedding  # imported here so Ollama-only users don't need it
        # The model downloads once (to ~/.cache or FASTEMBED_CACHE_PATH), then loads from disk.
        self.model = TextEmbedding(model_name=model_name)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [vec.tolist() for vec in self.model.embed(texts, batch_size=32)]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]
